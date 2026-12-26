import { connect, createServer } from 'node:net';

// Stands for a database that still answers small questions, but not the one about open work any more.
// It begins as soon as the first schedule is saved.
let isSilent = false;

createServer((client) => {
  const database = connect({ host: 'db', port: 5432 });
  let hasCreated = false;
  let isLosing = false;
  client.on('data', (data) => {
    if (data.includes('insert into schedules')) hasCreated = true;
    if (isSilent && data.includes('from occurrences')) isLosing = true;
    if (hasCreated && data.includes('commit')) isSilent = true;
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
