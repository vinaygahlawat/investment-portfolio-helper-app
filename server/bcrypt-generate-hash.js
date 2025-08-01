const bcrypt = require("bcrypt");
const readline = require("readline").createInterface({
  input: process.stdin,
  output: process.stdout,
});

async function generateHash() {
  readline.question(
    "Enter the password you want to hash: ",
    async (password) => {
      try {
        const saltRounds = 10;
        const hash = await bcrypt.hash(password, saltRounds);
        console.log("Generated hash: ", hash);
      } catch (err) {
        console.error("Error hashing password: ", err);
      } finally {
        readline.close();
      }
    }
  );
}

generateHash();
