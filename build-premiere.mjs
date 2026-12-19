// Target: Adobe Premiere 26.x. One portable sequence per .prproj.
import { buildPremiereBundle } from '@bevyl-ai/premiere-bundle-builder';
import { writeFileSync } from 'node:fs';
import { gunzipSync, gzipSync } from 'node:zlib';

const cuts = [0,64,129,244,450,656,720,780];
const frame = {width:1080,height:1920};
for (const version of ['Final','Clean','Clean branded']) {
  const media = new Map(), tracks = [];
  function add(key, file, data) {
    media.set(key, {file:null, displayName:file, path:'edit/'+file, ...data});
  }
  function track(id, items) {tracks.push({id,items})}
  function shots(name, file, layer, begin, end, frames) {
    add('video:'+name,file,{kind:'video', ...frame, durationFrames:frames});
    const items=[];
    for (let i=begin;i<end;i++) {
      items.push({id:name+'-'+i, type:layer?'video_overlay':'video',videoId:name,from:cuts[i],
        durationInFrames:cuts[i+1]-cuts[i], videoStartFromInSeconds:cuts[i]/30,
        volume:100, isMuted:true, stackingOrder:layer});
    }
    track(name,items);
  }
  const final = version==='Final';
  const branded = version!=='Clean';
  shots('clean','No_type.mp4',0,0,7,780);
  if(branded) shots('chat','Conversation.mp4',1,final?0:6,7,780);
  if(final) shots('titles','Headlines.mov',2,0,6,720);
  if(branded) {
    add('image:brand','End_lockup.png',{kind:'image',...frame});
    track('brand',[{id:'brand',type:'image',from:720,durationInFrames:60,stackingOrder:3}]);
  }
  add('audio:music','Play_Techno_26s.wav',{kind:'audio',channels:2,sampleRate:48000,durationSamples:1248000});
  track('score',[{id:'music',type:'audio',from:0,durationInFrames:780,volume:100}]);
  const {files}=buildPremiereBundle(tracks,{
    fonts:new Map(),media,sequence:{...frame,name:'The Human Loop - '+version,
    frameRate:{numerator:30,denominator:1},durationFrames:780}
  },{logger:console});
  let xml=gunzipSync(files.get('project.prproj')).toString('utf8');
  // The builder assumes opaque AVC video. Mark the animation plate as
  // QuickTime RLE with straight alpha, following the transparent PNG profile.
  if(final){
    let found=false;
    const ref=xml.match(/<VideoStream ObjectRef="(\d+)"\s*\/>\s*<RelativePath>edit\/Headlines.mov<\/RelativePath>/);
    if(!ref)throw Error('Check MOV stream reference');
    xml=xml.replace(new RegExp('<VideoStream ObjectID="'+ref[1]+'"[^>]*>[\\s\\S]*?</VideoStream>'),stream=>{
      found=true;
      return stream.replace('1635148593','1919706400').replace('<AlphaType>3</AlphaType>','<AlphaType>1</AlphaType>').replace('<IgnoreAlpha>true</IgnoreAlpha>','');
    });
    if(!found)throw Error('MOV not found');
  }
  writeFileSync('Human Loop - '+version+'.prproj',gzipSync(xml,{level:9}));
}
