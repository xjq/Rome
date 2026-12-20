package com.roma320.app;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.widget.Button;
import android.widget.TextView;

public class MainActivity extends Activity {
  private final Handler handler = new Handler(Looper.getMainLooper());
  private TextView status;
  private Button open;
  private int tries;

  @Override
  protected void onCreate(Bundle savedInstanceState) {
    super.onCreate(savedInstanceState);
    setContentView(R.layout.activity_main);
    status = findViewById(R.id.status);
    open = findViewById(R.id.open);
    open.setOnClickListener(v -> launchBrowser());
    startForegroundService(new Intent(this, RomaService.class));
    waitForServer();
  }

  private void waitForServer() {
    handler.postDelayed(() -> {
      if (RomaService.port > 0) {
        status.setText("本地场景已就绪。请在 Quest 浏览器中打开，然后点“进入 VR”。");
        open.setEnabled(true);
        launchBrowser();
        return;
      }
      if (RomaService.port < 0 || ++tries > 40) {
        status.setText("本地场景启动失败，请重新打开应用。");
        return;
      }
      waitForServer();
    }, 150);
  }

  private void launchBrowser() {
    if (RomaService.port <= 0) return;
    String url = "http://127.0.0.1:" + RomaService.port + "/?quest=1&apk=1&site=colosseum&era=restored&view=view";
    Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
    intent.setPackage("com.oculus.browser");
    try {
      startActivity(intent);
    } catch (Exception missing) {
      intent.setPackage(null);
      try {
        startActivity(intent);
      } catch (Exception error) {
        status.setText("找不到可用浏览器。请安装或启用 Quest 浏览器后再试。");
      }
    }
  }
}
