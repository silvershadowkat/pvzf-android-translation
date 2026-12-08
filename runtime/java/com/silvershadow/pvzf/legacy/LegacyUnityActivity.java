package com.silvershadow.pvzf.legacy;
import android.app.Activity;
import android.os.Bundle;
import android.content.*;
import android.content.res.Configuration;
import android.view.*;
import android.widget.*;
import android.graphics.Color;
import java.lang.reflect.*;
/** Hosts the old Unity Java player in a dedicated process; no modern runtime is loaded here. */
public final class LegacyUnityActivity extends Activity {
 private static java.lang.ref.WeakReference<LegacyUnityActivity> active=new java.lang.ref.WeakReference<>(null);
 public static String storagePath()throws java.io.IOException{LegacyUnityActivity activity=active.get();if(activity==null)throw new java.io.IOException("Legacy Activity unavailable");return activity.getExternalFilesDir(null).getCanonicalPath();}
 public static native void dispatchAction(int action);
 public static void requestExit(){LegacyUnityActivity activity=active.get();if(activity!=null)activity.runOnUiThread(()->{if(activity.exiting)return;activity.exiting=true;Intent back=new Intent();back.setClassName(activity,"com.silvershadow.pvzf.EnglishActivity");back.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TASK);activity.startActivity(back);activity.finish();});}
 private boolean exiting;
 private View exitControl,bookControl;
 public static void showLegacyControls(boolean visible){LegacyUnityActivity activity=active.get();if(activity!=null)activity.runOnUiThread(()->{int state=visible?View.VISIBLE:View.GONE;if(activity.exitControl!=null)activity.exitControl.setVisibility(state);if(activity.bookControl!=null)activity.bookControl.setVisibility(state);});}
 private int dp(int value){return Math.round(value*getResources().getDisplayMetrics().density);}
 private Object player;private Class<?> unity;private LegacyContext isolated;
 @Override protected void attachBaseContext(Context base){
  try{if(LegacyModule.current==null){super.attachBaseContext(base);return;}isolated=new LegacyContext(base,LegacyModule.current);super.attachBaseContext(isolated);}
  catch(Exception e){throw new IllegalStateException("Cannot attach isolated Season 1 resources",e);}
 }
 @Override protected void onCreate(Bundle state){super.onCreate(state);if(isolated==null){startActivity(new Intent(this,LegacyBootstrapActivity.class));finish();return;}active=new java.lang.ref.WeakReference<>(this);getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN|WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
  try{
   ClassLoader loader=isolated.getClassLoader();Thread.currentThread().setContextClassLoader(loader);
   Class<?> bridge=loader.loadClass("com.silvershadow.pvzf.EnglishActivity");
   if(bridge.getClassLoader()!=loader)throw new IllegalStateException("Legacy translator escaped its classloader");
   bridge.getMethod("prepareProcess",Context.class).invoke(null,isolated.translationContext());
   unity=loader.loadClass("com.unity3d.player.UnityPlayer");
   if(unity.getClassLoader()!=loader)throw new IllegalStateException("Legacy Unity escaped its classloader");
   try{unity.getField("currentActivity").set(null,this);}catch(NoSuchFieldException ignored){}
   try{player=unity.getConstructor(Context.class).newInstance(this);}
   catch(NoSuchMethodException missing){
    Class<?> events=loader.loadClass("com.unity3d.player.IUnityPlayerLifecycleEvents");
    Object listener=Proxy.newProxyInstance(loader,new Class<?>[]{events},(p,m,a)->{runOnUiThread(()->finish());return null;});
    player=unity.getConstructor(Context.class,events).newInstance(this,listener);
   }
   FrameLayout content=new FrameLayout(this);content.addView((View)player,new FrameLayout.LayoutParams(-1,-1));
   Button exit=new Button(this);exitControl=exit;exit.setAllCaps(false);exit.setText("Return to 4.2");exit.setTextSize(12);exit.setTextColor(Color.WHITE);exit.setBackgroundColor(Color.rgb(208,0,0));exit.setOnClickListener(v->requestExit());
   FrameLayout.LayoutParams lp=new FrameLayout.LayoutParams(-2,dp(32),Gravity.RIGHT|Gravity.TOP);lp.topMargin=dp(6);lp.rightMargin=dp(6);content.addView(exit,lp);
   Button book=new Button(this);bookControl=book;book.setAllCaps(false);book.setText("Season 1 Almanac");book.setTextSize(12);book.setTextColor(Color.WHITE);book.setBackgroundColor(Color.rgb(23,23,28));book.setOnClickListener(v->dispatchAction(1));FrameLayout.LayoutParams bp=new FrameLayout.LayoutParams(-2,dp(32),Gravity.LEFT|Gravity.TOP);bp.topMargin=dp(6);bp.leftMargin=dp(6);content.addView(book,bp);setContentView(content);((View)player).requestFocus();
   android.util.Log.i("PvZFLegacy","Old Unity and translator loaded from "+LegacyModule.current.apk+"; legacy files="+getExternalFilesDir(null));
  }catch(Exception|LinkageError e){android.util.Log.e("PvZFLegacy","Legacy Unity initialization failed",e);new android.app.AlertDialog.Builder(this).setTitle("Season 1 startup failed").setMessage("Season 1 could not start. Your existing progress has not been removed.").setPositiveButton("Return to 4.2",(d,w)->{Intent back=new Intent();back.setClassName(this,"com.silvershadow.pvzf.EnglishActivity");back.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TASK);startActivity(back);finish();}).show();}
 }
 private Object invoke(String name,Class<?>[] types,Object...args){if(player==null)return null;try{return unity.getMethod(name,types).invoke(player,args);}catch(NoSuchMethodException ignored){return null;}catch(Exception e){android.util.Log.e("PvZFLegacy","Unity lifecycle failed: "+name,e);return null;}}
 private void event(String name){invoke(name,new Class<?>[0]);}
 @Override protected void onStart(){super.onStart();event("onStart");}
 @Override protected void onResume(){super.onResume();event("onResume");}
 @Override protected void onPause(){event("onPause");super.onPause();}
 @Override protected void onStop(){event("onStop");super.onStop();}
 @Override protected void onDestroy(){event("destroy");player=null;super.onDestroy();}
 @Override public void onTrimMemory(int level){super.onTrimMemory(level);if(level>=80)event("lowMemory");}
 @Override public void onLowMemory(){super.onLowMemory();event("lowMemory");}
 @Override public void onWindowFocusChanged(boolean focus){super.onWindowFocusChanged(focus);invoke("windowFocusChanged",new Class<?>[]{boolean.class},focus);}
 @Override public void onConfigurationChanged(Configuration c){super.onConfigurationChanged(c);invoke("configurationChanged",new Class<?>[]{Configuration.class},c);}
 @Override protected void onNewIntent(Intent i){super.onNewIntent(i);setIntent(i);invoke("newIntent",new Class<?>[]{Intent.class},i);}
 private boolean inject(InputEvent event){return Boolean.TRUE.equals(invoke("injectEvent",new Class<?>[]{InputEvent.class},event));}
 @Override public boolean dispatchKeyEvent(KeyEvent event){return event.getAction()==KeyEvent.ACTION_MULTIPLE?inject(event):super.dispatchKeyEvent(event);}
 @Override public boolean onKeyDown(int code,KeyEvent event){return player==null?super.onKeyDown(code,event):inject(event);}
 @Override public boolean onKeyUp(int code,KeyEvent event){return player==null?super.onKeyUp(code,event):inject(event);}
 @Override public boolean onTouchEvent(MotionEvent event){return player==null?super.onTouchEvent(event):inject(event);}
 @Override public boolean onGenericMotionEvent(MotionEvent event){return player==null?super.onGenericMotionEvent(event):inject(event);}
}
