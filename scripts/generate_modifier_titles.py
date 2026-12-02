"""Regenerate the complete-record, display-only Modifier Almanac title table."""
import argparse,json
from pathlib import Path

def render(records,fallback):
    def utf16_order(s):
        raw=s.encode('utf-16-le')
        return tuple(int.from_bytes(raw[i:i+2],'little') for i in range(0,len(raw),2))
    quote=lambda s:'u'+json.dumps(s,ensure_ascii=False)
    assert records[fallback]=='Obsidian Formation'
    out=['// Generated from reviewed complete records; do not edit by hand.','#pragma once','#include <string_view>','namespace modifierTitles {','inline constexpr std::u16string_view obsidianFormationSource='+quote(fallback)+';','struct Entry { std::u16string_view source, title; };','inline constexpr Entry entries[] = {']
    for key in sorted(records,key=utf16_order):
        out.append('    {'+quote(key)+', '+quote(records[key])+'},')
    out+=['};','inline const char16_t* resolve(std::u16string_view source, std::u16string_view separator, bool inAlmanac) {','    if (!inAlmanac || separator != u"：") return nullptr;','    size_t lo=0, hi=sizeof(entries)/sizeof(entries[0]);','    while (lo < hi) { size_t mid=lo+(hi-lo)/2;','        int order=source.compare(entries[mid].source);','        if (order==0) return entries[mid].title.data();','        if (order<0) hi=mid; else lo=mid+1;','    }','    return nullptr;','}','}']
    return '\n'.join(out)+'\n'

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');p.add_argument('--version',choices=('4.1','4.2'),default='4.2');a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    fallback=json.loads((root/'assets/prerelease10-4.1-review.json').read_text('utf8'))['native_fallbacks'][0]['source']
    asset='prerelease1-4.2-modifier-titles.json' if a.version=='4.2' else 'prerelease10-modifier-titles.json'
    records=json.loads((root/'assets'/asset).read_text('utf8'))
    if a.version=='4.2':
        review=json.loads((root/'assets/odyssey-4.2-rework-review.json').read_text('utf8'))
        records.update(review['modifier_titles'])
        supplemental=root/'assets/prerelease7-4.2-full-catalog-review.json'
        if supplemental.exists():records.update(json.loads(supplemental.read_text('utf8'))['modifier_titles'])
    output=render(records,fallback)
    target=root/'runtime/modifier_titles.h'
    if a.check:assert target.read_text('utf8')==output,'Regenerate modifier_titles.h'
    else:target.write_text(output,'utf8')
if __name__=='__main__':main()
