package com.silvershadow.pvzf;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.util.Log;
import org.json.*;
import java.io.*;
import java.util.*;
import java.util.regex.*;

/** Dedicated older-edition bootstrap. Does not copy files or access saves. */
public final class EnglishActivity extends Activity {
    private static final String TAG="PvZFEnglish301";
    private static final Map<String,String> exact = new HashMap<>();
    private static final List<Rule> rules = new ArrayList<>();
    private static final Set<String> recipeNames = new HashSet<>();
    private static final Set<String> headingNames = new HashSet<>();
    // Recursive line/tag translation benefits from a Java cache too. Bound its
    // retained text bytes as well as entry count, including negative matches.
    private static final BoundedTextCache cache = new BoundedTextCache(1024,1024*1024);
    private static final Pattern SLOT = Pattern.compile("\\{(\\d+)\\}");
    private static final Pattern MARKUP = Pattern.compile("</?(?:color|size|b|i|u|s|nobr|align|voffset|font|mark|alpha|cspace|mspace|indent|line-height)(?:=[^<>]*)?>",Pattern.CASE_INSENSITIVE);
    private static final class Rule {
        final Pattern pattern; final String replacement,prefix; final boolean recipe,reviewedTemplate;
        Rule(String p,String r) {pattern=Pattern.compile(p);replacement=r;prefix=RegexPrefix.of(p);
            recipe=r.startsWith("You haven't discovered this plant yet!");
            reviewedTemplate=p.contains("([^\\r\\n]{1,160})");}
    }

    private static native void startRuntime();
    private static boolean prepared;
    public static synchronized void prepareProcess(Context context) throws Exception {
        if(prepared)return;
        byte[] bytes;
        try(InputStream in=context.getAssets().open("english/translations.json");ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] buffer=new byte[16384];int n;
            while((n=in.read(buffer))!=-1)out.write(buffer,0,n);
            bytes=out.toByteArray();
        }
        JSONObject data=new JSONObject(new String(bytes,"UTF-8"));
        JSONObject pairs=data.getJSONObject("exact");Iterator<String> keys=pairs.keys();
        while(keys.hasNext()){String k=keys.next();exact.put(k,pairs.getString(k));}
        JSONArray ingredients=data.getJSONArray("recipe_names");
        for(int i=0;i<ingredients.length();i++)recipeNames.add(ingredients.getString(i));
        JSONArray headings=data.optJSONArray("heading_names");
        if(headings!=null)for(int i=0;i<headings.length();i++)headingNames.add(headings.getString(i));
        JSONArray rs=data.getJSONArray("regex");
        for(int i=0;i<rs.length();i++){JSONArray row=rs.getJSONArray(i);rules.add(new Rule(row.getString(0),row.getString(1)));}
        System.loadLibrary("il2cpp");
        System.loadLibrary("pvzfenglish");
        startRuntime();prepared=true;
        Log.i(TAG,"3.0.1 dictionary ready: "+exact.size()+" exact, "+rules.size()+" whole-display rules");
    }
    @Override protected void onCreate(Bundle state){
        super.onCreate(state);
        try{prepareProcess(getApplicationContext());}
        catch(Exception|LinkageError e){throw new IllegalStateException("3.0.1 English setup failed",e);}
        Intent game=new Intent();game.setClassName(this,"com.unity3d.player.UnityPlayerActivity");
        startActivity(game);finish();
    }
    private static boolean containsChinese(String text) {
        for(int i=0;i<text.length();i++)if(text.charAt(i)>=0x3400&&text.charAt(i)<=0x9fff)return true;
        return false;
    }
    public static synchronized String translate(String text) {
        if(text==null||text.length()>16384)return text;
        boolean cjk=false;for(int i=0;i<text.length();i++){char c=text.charAt(i);if(c>=0x3400&&c<=0x9fff){cjk=true;break;}}
        if(!cjk)return text;
        String result=cache.get(text);if(result!=null)return result;
        result=exact.get(text);
        if(result==null) {
            String trimmed=text.trim();result=exact.get(trimmed);
            if(result!=null)result=text.substring(0,text.indexOf(trimmed))+result+text.substring(text.indexOf(trimmed)+trimmed.length());
        }
        if(result==null)for(Rule rule:rules) {
            if(!text.startsWith(rule.prefix))continue;
            Matcher m=rule.pattern.matcher(text);
            // Complete display match only; never rewrite a partial gameplay identifier.
            if(!m.matches())continue;
            if(rule.reviewedTemplate){
                // A generic numeric/unit template must not consume another
                // untranslated display, e.g. "11 damage/22 seconds" as one value.
                boolean validCaptures=true;
                for(int n=1;n<=m.groupCount();n++){
                    String value=m.group(n);if(value==null)continue;
                    boolean chinese=false;for(int j=0;j<value.length();j++)if(value.charAt(j)>=0x3400&&value.charAt(j)<=0x9fff){chinese=true;break;}
                    if(chinese&&!exact.containsKey(value)){validCaptures=false;break;}
                }
                if(!validCaptures)continue;
            }
            // This recipe rule describes named fusion ingredients. A global
            // '+' rule also matched research counters and modifier bonuses.
            if(rule.recipe&&(m.groupCount()!=2||!recipeNames.contains(m.group(1).trim())||!recipeNames.contains(m.group(2).trim())))continue;
            Matcher slots=SLOT.matcher(rule.replacement);StringBuffer b=new StringBuffer();boolean valid=true;
            while(slots.find()) {
                int n=Integer.parseInt(slots.group(1))+1;if(n>m.groupCount()){valid=false;break;}
                String value=m.group(n);if(rule.recipe&&value!=null)value=value.trim();
                String translated=exact.get(value);
                slots.appendReplacement(b,Matcher.quoteReplacement(translated!=null?translated:(value==null?"":value)));
            }
            if(valid){slots.appendTail(b);result=b.toString();break;}
        }
        // Older Abyss and Odyssey cards concatenate an enum name and a live
        // description. Only reviewed names may act as headings. Translate the
        // complete body separately, retaining the source if any CJK is unknown.
        if(result==null || containsChinese(result)){
            int colon=text.indexOf('：');
            if(colon>0&&colon<=100){
                String heading=text.substring(0,colon);
                if(headingNames.contains(heading)){
                    String label=exact.get(heading),body=translate(text.substring(colon+1));
                    boolean known=label!=null;
                    for(int i=0;known&&i<body.length();i++)if(body.charAt(i)>=0x3400&&body.charAt(i)<=0x9fff)known=false;
                    if(known)result=label.replace('\n',' ')+": "+body;
                }
            }
        }
        // Almanac panels combine translated headings with Chinese effect lines.
        // Apply the same complete-match policy to each line, retaining line endings.
        if((result==null || containsChinese(result)) && text.indexOf('\n')>=0) {
            StringBuilder lines=new StringBuilder();int start=0;
            while(start<text.length()) {
                int end=text.indexOf('\n',start);if(end<0)end=text.length();
                int contentEnd=end;if(contentEnd>start && text.charAt(contentEnd-1)=='\r')contentEnd--;
                lines.append(translate(text.substring(start,contentEnd)));
                lines.append(text,contentEnd,end);if(end<text.length())lines.append('\n');
                start=end+1;
            }
            result=lines.toString();
        }
        // PC translates styled text segments separately. Preserve every tag
        // verbatim and translate only complete text spans between recognized TMP
        // tags. Never strip tags or do unrestricted substring replacements.
        if(result==null || result.equals(text)) {
            Matcher tags=MARKUP.matcher(text);
            StringBuilder styled=new StringBuilder();int start=0;boolean found=false;
            while(tags.find()) {
                found=true;styled.append(translate(text.substring(start,tags.start())));
                styled.append(tags.group());start=tags.end();
            }
            if(found){styled.append(translate(text.substring(start)));result=styled.toString();}
        }
        if(result==null)result=text;
        cache.put(text,result);return result;
    }
}
