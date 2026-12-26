import { execFile } from 'node:child_process';
import { closeSync, constants, openSync } from 'node:fs';
import { mkdtemp, rm } from 'node:fs/promises';
import { Socket } from 'node:net';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { setImmediate as nextLook } from 'node:timers/promises';
import { promisify } from 'node:util';

const run = promisify(execFile);

/** How much is kept of each stream, from its end. */
const KEPT_BYTES = 8_192;
const READ_BYTES = 65_536;
/** How long the end of both streams together is waited for, after the end of the command. */
const WAIT_LIMIT_MS = 100;

/** The end of what a command wrote to one stream. */
export interface StreamTail {
  readonly bytes: Buffer;
  /** There was more before it. */
  readonly truncated: boolean;
  /** The end of the stream was not seen, or reading failed. Something may be missing after it. */
  readonly incomplete: boolean;
}

export interface Output {
  readonly stdout: StreamTail;
  readonly stderr: StreamTail;
}

/** Reads all the time, so that a command never waits for its output, and keeps only the end. */
class TailReader {
  /** Settles when nothing more can come. */
  readonly closed: Promise<void>;
  readonly #socket: Socket;
  /** The end so far, at the beginning of this buffer. */
  readonly #kept = Buffer.alloc(KEPT_BYTES);
  #keptLength = 0;
  #isTruncated = false;
  #hasEnded = false;

  constructor(pipe: number) {
    // Always the same buffer, so that the amount of output does not matter for the memory.
    const buffer = Buffer.alloc(READ_BYTES);
    const callback = (length: number): boolean => {
      this.#keep(buffer.subarray(0, length));
      return true;
    };
    this.#socket = new Socket({
      fd: pipe,
      readable: true,
      writable: false,
      onread: { buffer, callback },
    });
    this.closed = new Promise((resolve) => {
      this.#socket.once('end', () => {
        this.#hasEnded = true;
        resolve();
      });
      // An error says nothing about the command, only that something may be missing.
      this.#socket.on('error', () => resolve());
      this.#socket.once('close', () => resolve());
    });
    this.#socket.resume();
  }

  /** Copies what it keeps, because the chunk is overwritten by the next one. */
  #keep(chunk: Buffer): void {
    this.#isTruncated ||= this.#keptLength + chunk.length > KEPT_BYTES;
    const added = chunk.subarray(-KEPT_BYTES);
    const staying = Math.min(this.#keptLength, KEPT_BYTES - added.length);
    this.#kept.copyWithin(0, this.#keptLength - staying, this.#keptLength);
    this.#kept.set(added, staying);
    this.#keptLength = staying + added.length;
  }

  /** Closes our side of the pipe. The result is fixed from now on. */
  finish(): StreamTail {
    this.#socket.destroy();
    return {
      bytes: this.#kept.subarray(0, this.#keptLength),
      truncated: this.#isTruncated,
      incomplete: !this.#hasEnded,
    };
  }
}

/** Both streams of one command, open before it is started. */
export interface CommandOutput {
  /** For the command: stdout and stderr. */
  readonly writeEnds: readonly [number, number];
  /**
   * To be called once the command has them, or could not be started. Otherwise nothing ends. Never
   * fails.
   */
  closeWriteEnds(): void;
  /** To be called at the end of the command. Never fails, and ends within the limit. */
  finish(): Promise<Output>;
}

/**
 * Named pipes that every user may write to, but not read. Node itself would give the command
 * sockets, and with those `echo text > /dev/stderr` fails, because Linux cannot open them again.
 */
export async function openOutput(): Promise<CommandOutput> {
  const opened: number[] = [];
  const readers: TailReader[] = [];
  const closeWriteEnds = () => {
    for (const pipe of opened.splice(0)) {
      try {
        closeSync(pipe);
      } catch {
        // The command may run already, and this must not turn it into one that has not started. The
        // others are closed all the same. Never again: the number may belong to another file by now.
      }
    }
  };
  try {
    const directory = await mkdtemp(join(tmpdir(), 'output-'));
    try {
      const paths = [join(directory, 'stdout'), join(directory, 'stderr')] as const;
      await run('mkfifo', ['--mode=622', ...paths]);
      // Without waiting for a writer, which comes at once.
      const openReader = (path: string): TailReader => {
        const pipe = openSync(path, constants.O_RDONLY | constants.O_NONBLOCK);
        const reader = new TailReader(pipe);
        readers.push(reader);
        return reader;
      };
      const [stdout, stderr] = [openReader(paths[0]), openReader(paths[1])];
      const openWriter = (path: string): number => {
        const pipe = openSync(path, constants.O_WRONLY);
        opened.push(pipe);
        return pipe;
      };
      const writeEnds = [openWriter(paths[0]), openWriter(paths[1])] as const;
      return { writeEnds, closeWriteEnds, finish: () => finish(stdout, stderr) };
    } finally {
      // The pipes stay open without their names.
      await rm(directory, { recursive: true });
    }
  } catch (error) {
    closeWriteEnds();
    for (const reader of readers) reader.finish();
    // Without the code of the error, which would seem to describe the launch of the command.
    throw new Error(`the output could not be prepared: ${String(error)}`, { cause: error });
  }
}

async function finish(stdout: TailReader, stderr: TailReader): Promise<Output> {
  const bothClosed = Promise.all([stdout.closed, stderr.closed]);
  let timer: NodeJS.Timeout | undefined;
  const limit = new Promise<void>((resolve) => {
    timer = setTimeout(resolve, WAIT_LIMIT_MS);
  });
  await Promise.race([bothClosed, limit]);
  clearTimeout(timer);
  // If the service itself was held up, what has arrived meanwhile is read before giving up. One look
  // often finds the last data, and only the next one the end after it. If that is not enough, a
  // complete output is marked as possibly incomplete. That is careful, not wrong.
  for (let look = 0; look < 2; look += 1) await Promise.race([bothClosed, nextLook()]);
  return { stdout: stdout.finish(), stderr: stderr.finish() };
}
