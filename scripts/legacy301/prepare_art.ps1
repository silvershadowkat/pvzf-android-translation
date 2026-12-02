# Format generated English art for the original Unity canvases. Atlas edits
# are confined to reviewed sprite/text rectangles, leaving neighbors intact.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies @('System.Drawing.Common','System.Drawing.Primitives','System.Runtime','System.Private.Windows.GdiPlus','System.Private.Windows.Core') -TypeDefinition @'
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
public static class LetteringMixer {
 static bool redMode=false;
 static bool Paint(Color c) {if(redMode)return c.R>125 && c.R>c.G*1.45 && c.R>c.B*1.5 && c.G<125 && c.B<125;return Math.Min(c.R,Math.Min(c.G,c.B))>95 && Math.Max(c.R,Math.Max(c.G,c.B))-Math.Min(c.R,Math.Min(c.G,c.B))<65;}
 public static void Apply(Bitmap target,Bitmap source,Rectangle dst,Rectangle crop) { ApplyInk(target,source,dst,crop,false); }
 public static void ApplyInk(Bitmap target,Bitmap source,Rectangle dst,Rectangle crop,bool red) {
 redMode=red;
  using(var original=(Bitmap)target.Clone())
  using(var glyph=new Bitmap(dst.Width,dst.Height,PixelFormat.Format32bppArgb)) {
   using(var g=Graphics.FromImage(glyph)) {g.InterpolationMode=InterpolationMode.HighQualityBicubic;g.DrawImage(source,new Rectangle(0,0,dst.Width,dst.Height),crop,GraphicsUnit.Pixel);}
   bool[,] mask=new bool[dst.Width,dst.Height];
   for(int y=0;y<dst.Height;y++)for(int x=0;x<dst.Width;x++)if(Paint(original.GetPixel(dst.X+x,dst.Y+y)))
    for(int dy=-4;dy<=4;dy++)for(int dx=-4;dx<=4;dx++)if(x+dx>=0&&y+dy>=0&&x+dx<dst.Width&&y+dy<dst.Height)mask[x+dx,y+dy]=true;
   int[] directions={1,0,-1,0,0,1,0,-1,1,1,-1,1,1,-1,-1,-1};
   for(int y=0;y<dst.Height;y++)for(int x=0;x<dst.Width;x++) {
    int px=dst.X+x,py=dst.Y+y;Color old=original.GetPixel(px,py),background=old;
    if(mask[x,y]&&old.A>0) {
     double r=0,gg=0,b=0,total=0;
     for(int k=0;k<directions.Length;k+=2)for(int d=1;d<=40;d++) {
      int nx=px+directions[k]*d,ny=py+directions[k+1]*d;
      if(nx<0||ny<0||nx>=original.Width||ny>=original.Height)break;
      Color v=original.GetPixel(nx,ny);
      if(nx>=dst.X&&ny>=dst.Y&&nx<dst.Right&&ny<dst.Bottom&&mask[nx-dst.X,ny-dst.Y])continue;
      if(v.A<200||Paint(v)||(redMode && (v.R<150 || v.G<105 || v.B>160)))continue;
      double weight=1.0/(d*d);r+=v.R*weight;gg+=v.G*weight;b+=v.B*weight;total+=weight;break;
     }
     if(total>0)background=Color.FromArgb(old.A,(int)(r/total),(int)(gg/total),(int)(b/total));
    }
    Color ink=glyph.GetPixel(x,y);int min=Math.Min(ink.R,Math.Min(ink.G,ink.B)),max=Math.Max(ink.R,Math.Max(ink.G,ink.B));
    double alpha=0;
    if(max-min<80 && min>100 && y<dst.Height*.9 && x>dst.Width*.02 && x<dst.Width*.98)alpha=Math.Min(1,(min-90)/165.0)*ink.A/255.0;
    if(redMode)alpha=Paint(ink) ? ink.A/255.0 : 0;
    int ir=redMode?ink.R:255,ig=redMode?ink.G:255,ib=redMode?ink.B:255;
    target.SetPixel(px,py,Color.FromArgb(old.A,(int)(background.R*(1-alpha)+ir*alpha),(int)(background.G*(1-alpha)+ig*alpha),(int)(background.B*(1-alpha)+ib*alpha)));
   }
  }
 }
}
'@
$taskWork=$env:PVZF301_WORK
if(-not $taskWork) {throw 'Set PVZF301_WORK to the extracted audit/build directory'}
$generatedRoot=$env:PVZF301_GENERATED_IMAGES
if(-not $generatedRoot) {throw 'Set PVZF301_GENERATED_IMAGES to the reviewed imagegen input directory'}
$artOut=Join-Path $taskWork 'art-prepared'
New-Item -ItemType Directory -Path $artOut -Force | Out-Null
$catalog=Get-Content -Raw (Join-Path $taskWork 'texture-audit.json') | ConvertFrom-Json
$regions=Get-Content -Raw (Join-Path $taskWork 'art-regions.json') | ConvertFrom-Json
$script:patchRects=@{}
$script:artManifest=[System.Collections.Generic.List[object]]::new()
function Bitmap-AtSize([string]$File,[int]$Width,[int]$Height) {
 $source=[System.Drawing.Image]::FromFile($File)
 $bitmap=[System.Drawing.Bitmap]::new($Width,$Height,[System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
 $graphics=[System.Drawing.Graphics]::FromImage($bitmap)
 $graphics.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
 $graphics.CompositingMode=[System.Drawing.Drawing2D.CompositingMode]::SourceCopy
 $graphics.DrawImage($source,[System.Drawing.Rectangle]::new(0,0,$Width,$Height))
 $graphics.Dispose();$source.Dispose();return $bitmap
}
function Generated([string]$Prefix) { return (Get-ChildItem -LiteralPath $generatedRoot -Filter ($Prefix+'*.png')).FullName }
function Save-Asset($Image,[int]$Id) {
 $Image.Save((Join-Path $artOut ($Id.ToString()+'.png')),[System.Drawing.Imaging.ImageFormat]::Png)
 $key=$Image.GetHashCode().ToString();$rectangles=@()
 if($script:patchRects.ContainsKey($key)) {$rectangles=@($script:patchRects[$key]);$script:patchRects.Remove($key)}
 $script:artManifest.Add(@{id=$Id;rectangles=$rectangles;whole=($rectangles.Count -eq 0)})
 $Image.Dispose()
}
function Patch($Base,$Source,[System.Drawing.Rectangle]$Destination,[System.Drawing.Rectangle]$SourceRect,[bool]$KeepAlpha=$false) {
 $key=$Base.GetHashCode().ToString()
 if(-not $script:patchRects.ContainsKey($key)) {$script:patchRects[$key]=[System.Collections.Generic.List[object]]::new()}
 $script:patchRects[$key].Add(@{x=$Destination.X;y=$Destination.Y;width=$Destination.Width;height=$Destination.Height;preserved_alpha=$KeepAlpha})
 if($KeepAlpha) {[LetteringMixer]::Apply($Base,$Source,$Destination,$SourceRect);return}
 $old=$Base.Clone($Destination,[System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
 $g=[System.Drawing.Graphics]::FromImage($Base)
 $g.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
 $g.CompositingMode=[System.Drawing.Drawing2D.CompositingMode]::SourceCopy
 $g.DrawImage($Source,$Destination,$SourceRect,[System.Drawing.GraphicsUnit]::Pixel);$g.Dispose()
 if($KeepAlpha) {
  for($y=0;$y -lt $Destination.Height;$y++) { for($x=0;$x -lt $Destination.Width;$x++) {
   $c=$Base.GetPixel($Destination.X+$x,$Destination.Y+$y);$a=$old.GetPixel($x,$y).A
   $Base.SetPixel($Destination.X+$x,$Destination.Y+$y,[System.Drawing.Color]::FromArgb($a,$c.R,$c.G,$c.B))
  }}
 }
 $old.Dispose()
}
function Rect([double]$X,[double]$Y,[double]$Width,[double]$Height) {
 return [System.Drawing.Rectangle]::FromLTRB([int][Math]::Floor($X),[int][Math]::Floor($Y),[int][Math]::Ceiling($X+$Width),[int][Math]::Ceiling($Y+$Height))
}
# Whole icons retain their original canvas, and get a rectangular Unity mesh.
$whole=@{1735='exec-9362f0fc';1487='exec-1b62d3e7';792='exec-c8b61627';1003='exec-c8b61627';1050='exec-a9d174b6';1687='exec-a9d174b6';2252='exec-7e927def'}
foreach($entry in $whole.GetEnumerator()) {
 $row=$catalog | Where-Object id -eq $entry.Key
 Save-Asset (Bitmap-AtSize (Generated $entry.Value) $row.width $row.height) $entry.Key
}
# Seasonal logos and legacy Odyssey signs: only their isolated atlas regions.
foreach($spec in @(@{id=183;prefix='exec-9c5bf3f0';names=@('1','2','3','4')},@{id=156;prefix='exec-42dde2bf';names=@('1','11','2','22','3','33','4','44')})) {
 $row=$catalog | Where-Object id -eq $spec.id
 $base=[System.Drawing.Bitmap]::new($row.path);$new=Bitmap-AtSize (Generated $spec.prefix) $row.width $row.height
 foreach($r in ($regions | Where-Object { $_.texture -eq $spec.id -and $_.name -in $spec.names })) {
  $tr=$r.textureRect;$rect=Rect $tr.x ($row.height-$tr.y-$tr.height) $tr.width $tr.height
  Patch $base $new $rect $rect
 }
 $new.Dispose();Save-Asset $base $spec.id
}
# Replace credit lettering only, preserving the flower and gravestone artwork.
foreach($spec in @(@{ids=@(1434);prefix='exec-bfc31b64';box=@(0,510,524,102)},@{ids=@(1146,2199);prefix='exec-e9ffd0c5';box=@(315,352,160,90)})) {
 foreach($id in $spec.ids) {
  $row=$catalog | Where-Object id -eq $id;$base=[System.Drawing.Bitmap]::new($row.path);$new=Bitmap-AtSize (Generated $spec.prefix) $row.width $row.height
  $b=$spec.box;$rect=Rect $b[0] $b[1] $b[2] $b[3];Patch $base $new $rect $rect
  $new.Dispose();Save-Asset $base $id
 }
}
# English graffiti patches supplied by imagegen. Original body alpha and all
# pixels outside the text rectangles are retained for every damage variant.
$black=Bitmap-AtSize (Generated 'exec-17f3e925') 2048 2048
$red=Bitmap-AtSize (Generated 'exec-7058c2ae') 1369 561
$blackPatch=Rect 390 580 190 120
$redPatch=Rect 835 250 365 245
foreach($id in @(498,507)) {
 $row=$catalog | Where-Object id -eq $id;$base=[System.Drawing.Bitmap]::new($row.path)
 foreach($r in ($regions | Where-Object { $_.texture -eq $id -and $_.name -match '^damage[012][bc]?$' })) {
  $tr=$r.textureRect;$rx=.60;$ry=.43;$rw=.27;$rh=.45
  if($r.name.EndsWith('b')) {$rx=.63;$ry=.48;$rw=.26;$rh=.4}
  if($r.name.EndsWith('c')) {$rx=.65;$ry=.56;$rw=.25;$rh=.37}
  $rect=Rect ($tr.x+$tr.width*$rx) ($row.height-$tr.y-$tr.height+$tr.height*$ry) ($tr.width*$rw) ($tr.height*$rh)
  if($id -eq 498) {Patch $base $black $rect $blackPatch $true} else {Patch $base $red $rect $redPatch $true}
 }
 Save-Asset $base $id
}
foreach($id in @(871,1015,1205,1918,2175,1289,2328)) {
 $row=$catalog | Where-Object id -eq $id;$base=[System.Drawing.Bitmap]::new($row.path)
 $rect=Rect ($row.width*.60) ($row.height*.43) ($row.width*.28) ($row.height*.45)
 if($id -eq 1289) {$rect=Rect 1100 685 360 230}
 if($id -eq 2328) {$rect=Rect 830 545 365 235}
 if($id -in @(871,1015,1289)) {Patch $base $red $rect $redPatch $true} else {Patch $base $black $rect $blackPatch $true}
 Save-Asset $base $id
}
# Qing zombie: isolate only the generated English lettering. The portrait uses
# exactly the same paper pixels, translated by (-385,-536), with its arms
# occluding the chest badge. Transfer only matching original pixels there.
$qrow=$catalog | Where-Object id -eq 635
$qold=[System.Drawing.Bitmap]::new($qrow.path)
$qbase=[System.Drawing.Bitmap]::new($qrow.path)
$qnew=Bitmap-AtSize (Generated 'exec-c66ddefb') 1024 1024
$paper=Rect 495 625 155 152
[LetteringMixer]::ApplyInk($qbase,$qnew,$paper,$paper,$true)
$badge=Rect 28 635 100 66
[LetteringMixer]::Apply($qbase,$qnew,$badge,$badge)
$key=$qbase.GetHashCode().ToString()
$script:patchRects[$key]=@(@{x=495;y=625;width=155;height=152;preserved_alpha=$true},@{x=28;y=635;width=100;height=66;preserved_alpha=$true})
$prow=$catalog | Where-Object id -eq 794
$portrait=[System.Drawing.Bitmap]::new($prow.path)
foreach($spec in @(@{rect=$paper;dx=-385;dy=-536})) {
 $r=$spec.rect
 for($y=$r.Top;$y -lt $r.Bottom;$y++) {for($x=$r.Left;$x -lt $r.Right;$x++) {
  $px=$x+$spec.dx;$py=$y+$spec.dy
  if($px -lt 0 -or $py -lt 0 -or $px -ge $portrait.Width -or $py -ge $portrait.Height) {continue}
  $a=$qold.GetPixel($x,$y);$b=$portrait.GetPixel($px,$py)
  if($a.A -gt 200 -and [Math]::Abs([int]$a.R-$b.R)+[Math]::Abs([int]$a.G-$b.G)+[Math]::Abs([int]$a.B-$b.B) -lt 30) {
   $n=$qbase.GetPixel($x,$y);$portrait.SetPixel($px,$py,[System.Drawing.Color]::FromArgb($b.A,$n.R,$n.G,$n.B))
  }
 }}
}
[LetteringMixer]::Apply($portrait,$qnew,(Rect 296 365 65 34),(Rect 40 665 65 34))
$script:patchRects[$portrait.GetHashCode().ToString()]=@(@{x=110;y=89;width=155;height=152;preserved_alpha=$true},@{x=296;y=365;width=65;height=34;preserved_alpha=$true})
Save-Asset $portrait 794
Save-Asset $qbase 635
$qold.Dispose();$qnew.Dispose()

$black.Dispose();$red.Dispose()
$script:artManifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $artOut 'manifest.json')
Write-Output ('Prepared English texture canvases: '+(Get-ChildItem -LiteralPath $artOut -Filter '*.png').Count)
