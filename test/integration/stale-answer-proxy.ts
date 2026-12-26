import { connect, createServer } from 'node:net';

// Stands for a network that fails while the service is held up. After SIGUSR2, it holds back the
// next answer on the connection with the lock of the owner. After SIGHUP, that answer arrives, but
// nothing after it: the database has lost the connection, and the service does not learn of it.
let isArmed = false;
let deliver: (() => void) | undefined;
process.on('SIGUSR2', () => {
  isArmed = true;
});
process.on('SIGHUP', () => deliver?.());

createServer((client) => {
  const database = connect({ host: 'db', port: 5432 });
  let hasLock = false;
  let isSilent = false;
  client.on('data', (data) => {
    if (data.includes('pg_try_advisory_lock')) hasLock = true;
    if (!isSilent) database.write(data);
  });
  database.on('data', (data) => {
    if (!hasLock || !isArmed) return void client.write(data);
    isArmed = false;
    console.log('answer held');
    deliver = () => {
      isSilent = true;
      client.write(data);
      database.destroy();
      console.log('answer delivered');
    };
  });
  client.on('close', () => database.destroy());
  database.on('close', () => {
    if (!isSilent) client.destroy();
  });
  client.on('error', () => undefined);
  database.on('error', () => undefined);
}).listen(5432);
