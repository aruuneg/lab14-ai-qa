const fs = require('fs');
const path = require('path');

const headers = ['user_id', 'name', 'email', 'age', 'phone'];
const users = Array.from({ length: 20 }, (_, index) => {
  const number = String(index + 1).padStart(3, '0');
  return {
    user_id: `U${number}`,
    name: `Fictional User ${number}`,
    email: `user${number}@example.test`,
    age: String(22 + (index % 30)),
    phone: String(2025550100 + index),
  };
});

const badUsers = users.map((user) => ({ ...user }));
badUsers[4].user_id = badUsers[3].user_id;
badUsers[7].email = 'not-an-email';
badUsers[10].name = '';
badUsers[13].age = '-5';
badUsers[16].email = badUsers[2].email;
badUsers[19].phone = '123';

function csvEscape(value) {
  const text = String(value);
  return /[",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}

function writeCsv(fileName, rows) {
  const output = [
    headers.join(','),
    ...rows.map((row) => headers.map((header) => csvEscape(row[header])).join(',')),
    '',
  ].join('\r\n');
  fs.writeFileSync(path.join(__dirname, fileName), output, 'utf8');
}

writeCsv('users.csv', users);
writeCsv('users-bad.csv', badUsers);
console.log(`Generated ${users.length} fictional clean records and ${badUsers.length} seeded records.`);
