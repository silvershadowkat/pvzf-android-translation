package com.silvershadow.pvzf.legacy;
/** Android 6-7 fallback for the API 27 delegate-last loader. */
final class LegacyClassLoader extends dalvik.system.DexClassLoader {
 LegacyClassLoader(String apk,String optimized,String nativePath,ClassLoader parent){super(apk,optimized,nativePath,parent);}
 @Override protected synchronized Class<?> loadClass(String name,boolean resolve)throws ClassNotFoundException{
  if(name.startsWith("java.")||name.startsWith("javax.")||name.startsWith("android.")||name.startsWith("dalvik.")||name.startsWith("org.json.")||name.startsWith("org.xml.")||name.startsWith("org.w3c."))return super.loadClass(name,resolve);
  Class<?> result=findLoadedClass(name);if(result==null){try{result=findClass(name);}catch(ClassNotFoundException absent){result=super.loadClass(name,false);}}
  if(resolve)resolveClass(result);return result;
 }
}
