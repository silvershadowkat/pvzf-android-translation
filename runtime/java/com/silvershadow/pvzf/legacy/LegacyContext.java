package com.silvershadow.pvzf.legacy;
import android.content.*;
import android.content.pm.ApplicationInfo;
import android.content.res.*;
import android.view.LayoutInflater;
import java.io.*;
/** Separate resources and data roots. Never installs or imports a modern profile. */
final class LegacyContext extends ContextWrapper {
 private final Resources resources;private final AssetManager translationAssets;private final ApplicationInfo info;private final ClassLoader loader;
 private final File files,external,cache,code,data;
 LegacyContext(Context base,LegacyModule module)throws Exception{
  super(base);info=new ApplicationInfo(base.getApplicationInfo());
  data=directory(new File(base.getNoBackupFilesDir(),"abyss-season1-data"));
  files=directory(new File(data,"files"));cache=directory(new File(data,"cache"));code=directory(new File(data,"code_cache"));
  File outside=base.getExternalFilesDir(null);if(outside==null)throw new IOException("Game storage unavailable");
  external=directory(new File(outside,"abyss-season1"));
  info.nativeLibraryDir=module.libs.getAbsolutePath();info.dataDir=data.getAbsolutePath();
  ApplicationInfo resourceInfo=new ApplicationInfo(info);resourceInfo.sourceDir=resourceInfo.publicSourceDir=module.apk.getAbsolutePath();resourceInfo.splitSourceDirs=null;resourceInfo.splitPublicSourceDirs=null;
  translationAssets=base.getPackageManager().getResourcesForApplication(resourceInfo).getAssets();
  resources=base.getResources();
  loader=android.os.Build.VERSION.SDK_INT>=27&&!module.descriptor.optBoolean("qa_legacy_classloader",false)?Api27.create(module.apk.getAbsolutePath(),info.nativeLibraryDir,base.getClassLoader()):new LegacyClassLoader(module.apk.getAbsolutePath(),code.getAbsolutePath(),info.nativeLibraryDir,base.getClassLoader());
 }
 private static final class Api27{static ClassLoader create(String apk,String nativePath,ClassLoader parent){return new dalvik.system.DelegateLastClassLoader(apk,nativePath,parent);}}
 private static String leaf(String name){if(name==null||name.isEmpty()||name.equals(".")||name.equals("..")||!new File(name).getName().equals(name))throw new IllegalArgumentException("Invalid legacy file name");return name;}
 private static File directory(File p)throws IOException{if(!p.isDirectory()&&!p.mkdirs())throw new IOException("Cannot create legacy storage");return p;}
 Context translationContext(){return new ContextWrapper(this){@Override public AssetManager getAssets(){return translationAssets;}};}
 @Override public Context getApplicationContext(){return this;}
 @Override public Resources getResources(){return resources;}
 @Override public AssetManager getAssets(){return resources.getAssets();}
 @Override public ApplicationInfo getApplicationInfo(){return new ApplicationInfo(info);}
 @Override public String getPackageCodePath(){return info.sourceDir;}
 @Override public String getPackageResourcePath(){return info.sourceDir;}
 @Override public ClassLoader getClassLoader(){return loader;}
 @Override public File getFilesDir(){return files;}
 @Override public File getDataDir(){return data;}
 @Override public File getNoBackupFilesDir(){return files;}
 @Override public File getCacheDir(){return cache;}
 @Override public File getCodeCacheDir(){return code;}
 @Override public File getExternalFilesDir(String type){try{return type==null?external:directory(new File(external,leaf(type)));}catch(IOException e){throw new IllegalStateException(e);}}
 @Override public File[] getExternalFilesDirs(String type){return new File[]{getExternalFilesDir(type)};}
 @Override public SharedPreferences getSharedPreferences(String name,int mode){if(mode!=MODE_PRIVATE)throw new IllegalArgumentException("Legacy preferences must stay private");return super.getSharedPreferences("abyss-season1-"+leaf(name),mode);}
 @Override public boolean deleteSharedPreferences(String name){if(android.os.Build.VERSION.SDK_INT>=24)return super.deleteSharedPreferences("abyss-season1-"+leaf(name));return getSharedPreferences(name,MODE_PRIVATE).edit().clear().commit();}
 @Override public File getDatabasePath(String name){try{if(!leaf(name).equals(name))throw new IOException("Invalid legacy database name");return new File(directory(new File(data,"databases")),name);}catch(IOException e){throw new IllegalStateException(e);}}
 @Override public android.database.sqlite.SQLiteDatabase openOrCreateDatabase(String name,int mode,android.database.sqlite.SQLiteDatabase.CursorFactory factory){return openOrCreateDatabase(name,mode,factory,null);}
 @Override public android.database.sqlite.SQLiteDatabase openOrCreateDatabase(String name,int mode,android.database.sqlite.SQLiteDatabase.CursorFactory factory,android.database.DatabaseErrorHandler errors){if(mode!=MODE_PRIVATE)throw new IllegalArgumentException("Legacy databases must stay private");return android.database.sqlite.SQLiteDatabase.openOrCreateDatabase(getDatabasePath(name).getPath(),factory,errors);}
 @Override public boolean deleteDatabase(String name){return android.database.sqlite.SQLiteDatabase.deleteDatabase(getDatabasePath(name));}
 @Override public String[] databaseList(){String[] names=new File(data,"databases").list();return names==null?new String[0]:names;}
 @Override public boolean moveDatabaseFrom(Context source,String name){return false;}
 @Override public boolean moveSharedPreferencesFrom(Context source,String name){return false;}
 @Override public File getObbDir(){return getExternalFilesDir("obb");}
 @Override public File[] getObbDirs(){return new File[]{getObbDir()};}
 @Override public File getDir(String name,int mode){try{if(mode!=MODE_PRIVATE)throw new IllegalArgumentException("Legacy directories must stay private");return directory(new File(data,"app_"+leaf(name)));}catch(IOException e){throw new IllegalStateException(e);}}
 @Override public File getFileStreamPath(String name){return new File(files,leaf(name));}
 @Override public FileInputStream openFileInput(String name)throws FileNotFoundException{return new FileInputStream(getFileStreamPath(name));}
 @Override public FileOutputStream openFileOutput(String name,int mode)throws FileNotFoundException{if((mode&~MODE_APPEND)!=0)throw new IllegalArgumentException("Legacy files must stay private");return new FileOutputStream(getFileStreamPath(name),(mode&MODE_APPEND)!=0);}
 @Override public boolean deleteFile(String name){return getFileStreamPath(name).delete();}
 @Override public String[] fileList(){String[] result=files.list();return result==null?new String[0]:result;}
 @Override public File getExternalCacheDir(){return getExternalFilesDir("cache");}
 @Override public File[] getExternalCacheDirs(){return new File[]{getExternalCacheDir()};}
 @Override public Object getSystemService(String name){if(LAYOUT_INFLATER_SERVICE.equals(name))return ((LayoutInflater)super.getSystemService(name)).cloneInContext(this);return super.getSystemService(name);}
}
