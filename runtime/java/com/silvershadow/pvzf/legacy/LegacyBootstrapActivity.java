package com.silvershadow.pvzf.legacy;
import android.app.*;
import android.os.Bundle;
import android.content.Intent;
import android.graphics.Color;
import android.view.Gravity;
import android.widget.*;
public final class LegacyBootstrapActivity extends Activity {
 @Override protected void onCreate(Bundle state){super.onCreate(state);
  LinearLayout panel=new LinearLayout(this);panel.setOrientation(1);panel.setGravity(Gravity.CENTER);panel.setBackgroundColor(Color.rgb(8,8,11));
  TextView title=new TextView(this);title.setText("Abyss Season 1");title.setTextSize(24);title.setTextColor(Color.WHITE);panel.addView(title);
  TextView status=new TextView(this);status.setText("Verifying the isolated Season 1 runtime...");status.setTextColor(Color.rgb(181,181,190));panel.addView(status);setContentView(panel);
  new Thread(()->{try{LegacyModule.prepare(this);runOnUiThread(()->{if(isFinishing()||isDestroyed())return;startActivity(new Intent(this,LegacyUnityActivity.class));finish();});}
  catch(Exception|LinkageError e){android.util.Log.e("PvZFLegacy","Legacy setup failed",e);runOnUiThread(()->new AlertDialog.Builder(this).setTitle("Season 1 could not start").setMessage("The legacy runtime did not pass verification. Your 4.2 saves have not been imported or removed.").setPositiveButton("Return to 4.2",(d,w)->{Intent back=new Intent();back.setClassName(this,"com.silvershadow.pvzf.EnglishActivity");back.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TASK);startActivity(back);finish();}).show());}},"Season1Setup").start();
 }
}
