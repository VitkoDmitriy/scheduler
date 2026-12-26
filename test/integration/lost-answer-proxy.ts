import { connect, createServer } from 'node:net';

// Stands for a network that fails at the worst moment. The database saves the first start, but the
// answer to that COMMIT never arrives, and the connection stays open. Everything else gets through.
// CHANGE can name another change than a start: the beginning of its statement.
const CHANGE = process.env['CHANGE'] ?? 'insert into attempts';
let isFirst = true;

createServer((client) => {
  const database = connect({ host: 'db', port: 5432 });
  let isSaving = false;
  let isLosing = false;
  client.on('data', (data) => {
    if (isFirst && data.includes(CHANGE)) {
      isFirst = false;
      isSaving = true;
    } else if (isSaving && data.includes('commit')) {
      isSaving = false;
      isLosing = true;
      console.log('withholding the answer to the commit');
    }
    database.write(data);
  });
  database.on('data', (data) => {
    if (!isLosing) client.write(data);
  });
  client.on('close', () => database.destroy());
  database.on('close', () => client.destroy());
  client.on('error', () => undefined);
  database.on('error', () => undefined);
}).listen(5432);
