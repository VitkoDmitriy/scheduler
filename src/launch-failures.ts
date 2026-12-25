export type LaunchFailureReason =
  | 'working_directory_or_shell_missing'
  | 'working_directory_invalid'
  | 'no_permission'
  | 'command_too_large';

/** The operating system did not create the process of a command, so nothing was executed. */
export interface LaunchFailure {
  /** Null if trying again may help. That is also so for an unknown failure. */
  readonly permanentReason: LaunchFailureReason | null;
  readonly detail: string;
}

/** Linux gives the same answer for the directory and the shell, so the text names both. */
const PERMANENT: Readonly<Record<string, readonly [LaunchFailureReason, string]>> = {
  ENOENT: ['working_directory_or_shell_missing', 'the working directory or the shell is missing'],
  ENOTDIR: ['working_directory_invalid', 'the working directory is not a directory'],
  ELOOP: ['working_directory_invalid', 'the working directory has too many symbolic links'],
  ENAMETOOLONG: ['working_directory_invalid', 'the path of the working directory is too long'],
  EACCES: ['no_permission', 'no permission for the working directory or the shell'],
  EPERM: ['no_permission', 'no permission for the working directory or the shell'],
  E2BIG: ['command_too_large', 'the command and its variables are too large'],
};

export function describeLaunchFailure(error: unknown): LaunchFailure {
  const code = (error as NodeJS.ErrnoException | undefined)?.code;
  const permanent = code === undefined ? undefined : PERMANENT[code];
  if (permanent) {
    const [permanentReason, text] = permanent;
    return { permanentReason, detail: `${text} (${code})` };
  }
  return { permanentReason: null, detail: error instanceof Error ? error.message : String(error) };
}
