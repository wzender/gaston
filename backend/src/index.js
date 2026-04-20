import { createApp } from "./server.js";

const port = Number(process.env.NODE_PORT || 4000);
const app = createApp();

app.listen(port, () => {
  console.log(`Gaston backend listening on http://localhost:${port}`);
});
