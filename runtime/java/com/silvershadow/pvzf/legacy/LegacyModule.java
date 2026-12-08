package com.silvershadow.pvzf.legacy;
import android.content.Context;
import android.os.Build;
import android.os.Process;
import android.system.Os;
import org.json.*;
import java.io.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.*;
final class LegacyModule {
 static volatile LegacyModule current;
 final File apk,libs;final JSONObject descriptor;
 private LegacyModule(File a,File l,JSONObject d){apk=a;libs=l;descriptor=d;}
 static String hash(File f)throws Exception{MessageDigest md=MessageDigest.getInstance("SHA-256");try(InputStream in=new FileInputStream(f)){byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)md.update(b,0,n);}StringBuilder s=new StringBuilder();for(byte b:md.digest())s.append(String.format(java.util.Locale.ROOT,"%02x",b&255));return s.toString();}
 private static JSONObject descriptor(Context c)throws Exception{try(InputStream in=c.getAssets().open("legacy/season1-module.json");ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1)out.write(b,0,n);return new JSONObject(new String(out.toByteArray(),"UTF-8"));}}
 private static File dir(File f)throws IOException{if(!f.isDirectory()&&!f.mkdirs())throw new IOException("Cannot create legacy runtime directory");return f;}
 private static void copy(InputStream input,File target,String digest)throws Exception{
  File part=new File(target.getParentFile(),target.getName()+".part");
  if(!part.getCanonicalFile().getParentFile().equals(target.getCanonicalFile().getParentFile()))throw new IOException("Invalid module path");
  if(part.exists()&&!part.delete())throw new IOException("Cannot replace incomplete legacy module");
  try(InputStream in=input;FileOutputStream out=new FileOutputStream(part)){byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)out.write(b,0,n);out.getFD().sync();}
  if(!hash(part).equals(digest))throw new IOException("Legacy module verification failed");
  if(!part.setReadOnly())throw new IOException("Cannot protect legacy runtime");
  Os.rename(part.getAbsolutePath(),target.getAbsolutePath());
 }
 static String processName()throws IOException{if(Build.VERSION.SDK_INT>=28)return android.app.Application.getProcessName();try(FileInputStream in=new FileInputStream("/proc/self/cmdline")){byte[] bytes=new byte[256];int n=in.read(bytes),end=0;while(end<n&&bytes[end]!=0)++end;return new String(bytes,0,end,"UTF-8");}}
 static synchronized LegacyModule prepare(Context c)throws Exception{
  if(Build.VERSION.SDK_INT<23)throw new IOException("Season 1 requires Android 6 or newer");
  if(!c.getPackageName().concat(":abyss_season1").equals(processName()))throw new IllegalStateException("Legacy runtime requires its own process");
  JSONObject d=descriptor(c);String digest=d.getString("sha256");if(!digest.matches("[0-9a-f]{64}"))throw new IOException("Invalid legacy module identity");
  File root=dir(new File(c.getNoBackupFilesDir(),"abyss-season1-runtime/"+digest));File apk=new File(root,"season1.apk");
  if(!apk.isFile()||!hash(apk).equals(digest)){
   copy(c.getAssets().open("legacy/season1-host.apk"),apk,digest);
  }
  String abi=Process.is64Bit()?"arm64-v8a":"armeabi-v7a";
  JSONObject entries=d.getJSONObject("native").getJSONObject(abi);
  Iterator<String> names=entries.keys();while(names.hasNext()){String name=names.next();MessageDigest md=MessageDigest.getInstance("SHA-256");try(InputStream in=c.getAssets().open("legacy-native/"+abi+"/"+name)){byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)md.update(b,0,n);}StringBuilder h=new StringBuilder();for(byte b:md.digest())h.append(String.format(java.util.Locale.ROOT,"%02x",b&255));if(!h.toString().equals(entries.getString(name)))throw new IOException("Installed legacy library verification failed");}
  File libs=new File(c.getApplicationInfo().sourceDir+"!/assets/legacy-native/"+abi);
  current=new LegacyModule(apk,libs,d);return current;
 }
}
