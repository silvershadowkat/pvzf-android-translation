package com.silvershadow.pvzf;
import android.app.Application;
/** Prepare the render bridge even when Android restores Unity directly. */
public final class EnglishApplication extends Application {
    @Override public void onCreate(){
        super.onCreate();
        try{EnglishActivity.prepareProcess(this);}
        catch(Exception|LinkageError e){throw new IllegalStateException("3.0.1 English setup failed",e);}
    }
}
