const http = require("http");

const server = http.createServer((req, res) => {
  res.writeHead(200, { "Content-Type": "text/plain" });
  res.end("Hello from simple HTTP server!");
});

const PORT = 5003;

server.listen(PORT, () => {
  console.log(`Simple HTTP server listening on port ${PORT}`);
});
