package com.roma320.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.os.IBinder;

public class RomaService extends Service {
  static volatile int port;
  private AssetServer server;

  @Override
  public void onCreate() {
    super.onCreate();
    NotificationManager manager = getSystemService(NotificationManager.class);
    manager.createNotificationChannel(new NotificationChannel("roma", "ROMA", NotificationManager.IMPORTANCE_LOW));
    Notification notification = new Notification.Builder(this, "roma")
      .setContentTitle("ROMA")
      .setContentText("本地罗马城正在运行")
      .setSmallIcon(android.R.drawable.ic_media_play)
      .build();
    startForeground(1, notification);
    try {
      server = new AssetServer(getAssets());
      port = server.start();
    } catch (Exception error) {
      port = -1;
      error.printStackTrace();
    }
  }

  @Override
  public int onStartCommand(Intent intent, int flags, int startId) {
    return START_STICKY;
  }

  @Override
  public void onDestroy() {
    if (server != null) server.stop();
    port = 0;
    super.onDestroy();
  }

  @Override
  public IBinder onBind(Intent intent) {
    return null;
  }
}
