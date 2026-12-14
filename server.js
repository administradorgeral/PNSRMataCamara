import express from "express";
import path from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = Number(process.env.PORT) || 3000;
const HOST = "0.0.0.0";
const publicDir = path.join(__dirname, "publico");

app.use(
  express.static(publicDir, {
    extensions: ["html"],
    setHeaders(res, filePath) {
      if (filePath.endsWith(".geojson")) {
        res.setHeader("Content-Type", "application/geo+json; charset=utf-8");
      } else if (filePath.endsWith(".md")) {
        res.setHeader("Content-Type", "text/markdown; charset=utf-8");
      }
    },
  })
);

app.use((_req, res) => {
  res.status(404).sendFile(path.join(publicDir, "index.html"));
});

app.listen(PORT, HOST, () => {
  console.log(`PNMSR Mata da Câmara portal listening on http://${HOST}:${PORT}`);
});
