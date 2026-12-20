package com.roma320.app;

import android.content.res.AssetFileDescriptor;
import android.content.res.AssetManager;
import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.Locale;

final class AssetServer {
  private final AssetManager assets;
  private ServerSocket server;
  private volatile boolean running;

  AssetServer(AssetManager assets) {
    this.assets = assets;
  }

  int start() throws IOException {
    server = new ServerSocket(0, 32, InetAddress.getByName("127.0.0.1"));
    running = true;
    Thread thread = new Thread(this::loop, "roma-http");
    thread.setDaemon(true);
    thread.start();
    return server.getLocalPort();
  }

  void stop() {
    running = false;
    if (server != null) {
      try { server.close(); } catch (IOException ignored) {}
    }
  }

  private void loop() {
    while (running) {
      try {
        Socket socket = server.accept();
        Thread worker = new Thread(() -> handle(socket), "roma-http-client");
        worker.setDaemon(true);
        worker.start();
      } catch (IOException error) {
        if (running) error.printStackTrace();
      }
    }
  }

  private void handle(Socket socket) {
    try (Socket client = socket) {
      client.setSoTimeout(30000);
      InputStream raw = new BufferedInputStream(client.getInputStream());
      OutputStream out = new BufferedOutputStream(client.getOutputStream());
      String header = readHeaders(raw);
      if (header == null) return;
      String[] lines = header.split("\r\n");
      String[] parts = lines[0].split(" ");
      if (parts.length < 2) {
        writeStatus(out, 400, "Bad Request", "text/plain; charset=utf-8", "bad request".getBytes(StandardCharsets.UTF_8));
        return;
      }
      String method = parts[0].toUpperCase(Locale.US);
      if (!method.equals("GET") && !method.equals("HEAD")) {
        writeStatus(out, 405, "Method Not Allowed", "text/plain; charset=utf-8", "method".getBytes(StandardCharsets.UTF_8));
        return;
      }
      String path = parts[1];
      int query = path.indexOf('?');
      if (query >= 0) path = path.substring(0, query);
      path = URLDecoder.decode(path, StandardCharsets.UTF_8.name());
      if (path.equals("/")) path = "/index.html";
      if (path.contains("..")) {
        writeStatus(out, 403, "Forbidden", "text/plain; charset=utf-8", "forbidden".getBytes(StandardCharsets.UTF_8));
        return;
      }
      String asset = "www" + path;
      try {
        serveAsset(out, asset, method.equals("HEAD"));
      } catch (IOException missing) {
        if (path.contains(".")) {
          writeStatus(out, 404, "Not Found", "text/plain; charset=utf-8", "missing".getBytes(StandardCharsets.UTF_8));
        } else {
          serveAsset(out, "www/index.html", method.equals("HEAD"));
        }
      }
    } catch (Exception ignored) {
    }
  }

  private void serveAsset(OutputStream out, String asset, boolean head) throws IOException {
    String mime = mime(asset);
    try (AssetFileDescriptor fd = assets.openFd(asset)) {
      long length = fd.getLength();
      writeHead(out, 200, "OK", mime, length);
      if (!head) {
        try (InputStream in = fd.createInputStream()) {
          copy(in, out, length);
        }
      }
      out.flush();
      return;
    } catch (IOException compressed) {
      // Fall through to a streamed asset when the file is stored compressed.
    }
    try (InputStream in = assets.open(asset)) {
      ByteArrayOutputStream buffer = new ByteArrayOutputStream();
      copy(in, buffer, Long.MAX_VALUE);
      byte[] body = buffer.toByteArray();
      writeHead(out, 200, "OK", mime, body.length);
      if (!head) out.write(body);
      out.flush();
    }
  }

  private static String readHeaders(InputStream in) throws IOException {
    ByteArrayOutputStream buffer = new ByteArrayOutputStream();
    int prev = 0, cur;
    while ((cur = in.read()) != -1) {
      buffer.write(cur);
      if (prev == '\r' && cur == '\n' && buffer.size() >= 4) {
        byte[] data = buffer.toByteArray();
        int n = data.length;
        if (data[n - 4] == '\r' && data[n - 3] == '\n' && data[n - 2] == '\r' && data[n - 1] == '\n') {
          return buffer.toString(StandardCharsets.US_ASCII.name());
        }
      }
      prev = cur;
      if (buffer.size() > 16384) return null;
    }
    return buffer.size() == 0 ? null : buffer.toString(StandardCharsets.US_ASCII.name());
  }

  private static void writeStatus(OutputStream out, int code, String reason, String mime, byte[] body) throws IOException {
    writeHead(out, code, reason, mime, body.length);
    out.write(body);
    out.flush();
  }

  private static void writeHead(OutputStream out, int code, String reason, String mime, long length) throws IOException {
    String head = "HTTP/1.1 " + code + " " + reason + "\r\n"
      + "Content-Type: " + mime + "\r\n"
      + "Content-Length: " + length + "\r\n"
      + "Connection: close\r\n"
      + "Cache-Control: no-cache\r\n"
      + "Access-Control-Allow-Origin: *\r\n\r\n";
    out.write(head.getBytes(StandardCharsets.US_ASCII));
  }

  private static void copy(InputStream in, OutputStream out, long limit) throws IOException {
    byte[] buf = new byte[64 * 1024];
    long left = limit;
    while (left > 0) {
      int n = in.read(buf, 0, (int) Math.min(buf.length, left));
      if (n < 0) break;
      out.write(buf, 0, n);
      left -= n;
    }
  }

  private static String mime(String path) {
    String name = path.toLowerCase(Locale.US);
    if (name.endsWith(".html")) return "text/html; charset=utf-8";
    if (name.endsWith(".js")) return "text/javascript; charset=utf-8";
    if (name.endsWith(".css")) return "text/css; charset=utf-8";
    if (name.endsWith(".json") || name.endsWith(".geojson")) return "application/json";
    if (name.endsWith(".glb")) return "model/gltf-binary";
    if (name.endsWith(".jpg") || name.endsWith(".jpeg")) return "image/jpeg";
    if (name.endsWith(".png")) return "image/png";
    if (name.endsWith(".webp")) return "image/webp";
    if (name.endsWith(".svg")) return "image/svg+xml";
    if (name.endsWith(".wasm")) return "application/wasm";
    if (name.endsWith(".txt")) return "text/plain; charset=utf-8";
    return "application/octet-stream";
  }
}
