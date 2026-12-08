package com.silvershadow.pvzf;
import android.app.*;
import android.content.*;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.view.*;
import android.widget.*;
/** Main-menu choice only. Loading and game data remain in the separate legacy process. */
public final class Season1Launcher {
 private static java.lang.ref.WeakReference<Dialog> shown=new java.lang.ref.WeakReference<>(null);
 private static int dp(Activity a,int value){return Math.round(value*a.getResources().getDisplayMetrics().density);}
 public static void choose(){
  try{Class<?> unity=Class.forName("com.unity3d.player.UnityPlayer");Activity activity=(Activity)unity.getField("currentActivity").get(null);if(activity==null||activity.isFinishing())return;activity.runOnUiThread(()->show(activity));}
  catch(ReflectiveOperationException e){android.util.Log.e("PvZFSeason1","Abyss chooser unavailable",e);}
 }
 private static boolean currentEnabled(Activity activity){try(java.io.InputStream in=activity.getAssets().open("legacy/season1-module.json");java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream()){byte[] bytes=new byte[4096];int n;while((n=in.read(bytes))!=-1)out.write(bytes,0,n);return new org.json.JSONObject(new String(out.toByteArray(),"UTF-8")).optBoolean("current_abyss_enabled",false);}catch(Exception e){return false;}}
 private static void show(Activity activity){
  Dialog previous=shown.get();if(previous!=null&&previous.isShowing())return;
  Dialog dialog=new Dialog(activity);dialog.requestWindowFeature(Window.FEATURE_NO_TITLE);
  LinearLayout panel=new LinearLayout(activity);panel.setOrientation(LinearLayout.VERTICAL);panel.setPadding(dp(activity,20),dp(activity,20),dp(activity,20),dp(activity,12));panel.setBackgroundColor(Color.rgb(8,8,11));
  TextView title=new TextView(activity);title.setText("Choose Abyss season");title.setTextColor(Color.WHITE);title.setTextSize(22);panel.addView(title);
  TextView hint=new TextView(activity);hint.setText("Each season keeps its own progress.");hint.setTextColor(Color.rgb(181,181,190));hint.setTextSize(14);hint.setPadding(0,dp(activity,8),0,dp(activity,16));panel.addView(hint);
  if(currentEnabled(activity))add(activity,panel,"Abyss 4.2",true,()->{EnglishActivity.continueCurrentAbyss();dialog.dismiss();});
  add(activity,panel,"Abyss Season 1 (Classic)",false,()->{EnglishActivity.cancelAbyssChoice();dialog.dismiss();launch(activity);});
  add(activity,panel,"Cancel",false,()->{EnglishActivity.cancelAbyssChoice();dialog.dismiss();});
  dialog.setOnCancelListener(d->EnglishActivity.cancelAbyssChoice());
  dialog.setContentView(panel);dialog.show();Window window=dialog.getWindow();if(window!=null){window.setBackgroundDrawableResource(android.R.color.transparent);window.getDecorView().setSystemUiVisibility(activity.getWindow().getDecorView().getSystemUiVisibility());window.setLayout(Math.min(activity.getResources().getDisplayMetrics().widthPixels-dp(activity,32),dp(activity,420)),WindowManager.LayoutParams.WRAP_CONTENT);}shown=new java.lang.ref.WeakReference<>(dialog);
 }
 private static void add(Activity activity,LinearLayout panel,String text,boolean primary,Runnable action){
  Button button=new Button(activity);button.setAllCaps(false);button.setText(text);button.setTextSize(16);button.setTextColor(Color.WHITE);GradientDrawable background=new GradientDrawable();background.setColor(primary?Color.rgb(208,0,0):Color.rgb(23,23,28));background.setCornerRadius(dp(activity,4));background.setStroke(dp(activity,1),primary?Color.rgb(208,0,0):Color.rgb(181,181,190));button.setBackground(background);button.setOnClickListener(v->action.run());LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,dp(activity,46));lp.bottomMargin=dp(activity,8);panel.addView(button,lp);
 }
 private static void launch(Activity activity){
  if(android.os.Build.VERSION.SDK_INT<23){new AlertDialog.Builder(activity).setTitle("Abyss Season 1").setMessage("Season 1 requires Android 6 or newer.").setPositiveButton("OK",null).show();return;}
  Intent legacy=new Intent();legacy.setClassName(activity,"com.silvershadow.pvzf.legacy.LegacyBootstrapActivity");
  try{activity.startActivity(legacy);activity.finish();}
  catch(ActivityNotFoundException e){new AlertDialog.Builder(activity).setTitle("Season 1 unavailable").setMessage("This build does not contain the Season 1 module.").setPositiveButton("OK",null).show();}
 }
}
