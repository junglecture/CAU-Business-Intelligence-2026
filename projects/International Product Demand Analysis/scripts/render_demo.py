"""Encode an annotated walkthrough from verified actual application captures.

The video is a screenshot walkthrough without spoken narration. It does not
represent continuous screen recording or simulate unimplemented interactions.
"""
from __future__ import annotations

import json
import argparse
import textwrap

from PIL import Image, ImageDraw, ImageFont

from src.common import ROOT, checksum, json_write, now


def main():
    import imageio_ffmpeg
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',choices=['uci','thelook'],default='uci')
    dataset=parser.parse_args().dataset
    directory=ROOT/'report' if dataset=='uci' else ROOT/'report'/dataset
    demo=json.loads((directory/'demo_configuration.json').read_text(encoding='utf-8'))
    metadata=json.loads((ROOT/'report/screenshots/capture_metadata.json').read_text(encoding='utf-8'))
    a,b,origin=demo['market_a'],demo['market_b'],demo['origin_id']
    rows=[r for r in metadata['captures'] if r['origin_id']==origin and r['dataset_id']==demo['dataset_id']]
    captions=[
        (a,'Executive overview','Ten featured slots: when should a retailer adapt its assortment to a market?'),
        (a,'Market intelligence',f'Inspect {a}: historical support, local demand lift, customer coverage and concentration.'),
        (a,'Assortment planner','Read the selected strategy and validation evidence. The decision precedes the campaign test period.'),
        (a,'Collective purchasing intelligence','Examine behavioral groups, their geographic composition and explicit fallback labels.'),
        (a,'Product relationships','Inspect complementary products and their support. Co-purchases do not establish promotional sales uplift.'),
        (a,'Strategy evaluation','Retrospective results use future baskets, shared cohorts and paired uncertainty. Prediction tasks remain separate.'),
        (b,'Assortment planner',f'Contrast {b}: read its actual decision and the available validation support.'),
        (a,'Data quality and limitations',('Export the actual assortment. UCI describes one historical retailer; inventory, profit and causal uplift are unobserved.'
            if dataset=='uci' else 'TheLook behavior is synthetic. Its methodological findings do not independently confirm real consumer preferences.'))]
    sources=[]
    for country,module,caption in captions:
        matches=[r for r in rows if r['country']==country and r['module']==module]
        if not matches:
            raise ValueError(f'Missing actual screenshot: {country}, {module}')
        row=matches[-1]
        path=(ROOT/row['file']).resolve()
        if ROOT.resolve() not in path.parents or checksum(path)!=row['sha256']:
            raise ValueError('Screenshot integrity check failed')
        if row['source_recommendations_sha256']!=checksum(ROOT/'results'/demo['dataset_id']/'recommendations.parquet'):
            raise ValueError('Screenshots do not match current recommendation artifacts')
        if row.get('source_revised_recommendations_sha256')!=checksum(ROOT/'results'/demo['dataset_id']/'revision_recommendations.parquet'):
            raise ValueError('Screenshots do not match current evidence-aware rankings')
        sources.append((row,caption))
    size=(1440,1080)
    output=directory/'demo_walkthrough.mp4'
    writer=imageio_ffmpeg.write_frames(str(output),size,fps=2,codec='libx264',
        pix_fmt_in='rgb24',pix_fmt_out='yuv420p',quality=7,macro_block_size=2,
        output_params=['-movflags','+faststart','-threads','2'])
    writer.send(None)
    try:
        for i,(row,caption) in enumerate(sources,1):
            source=Image.open(ROOT/row['file']).convert('RGB')
            source.thumbnail((1440,960),Image.Resampling.LANCZOS)
            frame=Image.new('RGB',size,'#102c3c')
            frame.paste(source,((size[0]-source.width)//2,0))
            draw=ImageDraw.Draw(frame)
            font=ImageFont.load_default(size=22)
            draw.text((24,970),f'{i}/{len(sources)}  |  {origin}  |  {row["country"]}  |  Actual application capture',fill='white',font=font)
            for line,text in enumerate(textwrap.wrap(caption,105)):
                draw.text((24,1005+line*27),text,fill='white',font=font)
            for _ in range(20):
                writer.send(frame.tobytes())
    finally:
        writer.close()
    reader=imageio_ffmpeg.read_frames(str(output),pix_fmt='rgb24')
    decoded_metadata=next(reader)
    decoded_frames=sum(1 for _ in reader)
    if decoded_frames!=20*len(sources) or tuple(decoded_metadata['size'])!=size:
        raise ValueError('Encoded video failed independent frame-count or size verification')
    receipt={'created_at':now(),'file':output.relative_to(ROOT).as_posix(),'sha256':checksum(output),
        'duration_seconds':decoded_metadata['duration'],'fps':decoded_metadata['fps'],
        'decoded_frames':decoded_frames,'frame_size':list(decoded_metadata['size']),'format':'H.264 MP4',
        'kind':'Annotated walkthrough using actual application screenshots; no spoken narration',
        'dataset_id':demo['dataset_id'],'origin_id':origin,'markets':[a,b],
        'source_screenshots':[r for r,_ in sources],'fixture':False}
    json_write(directory/'video_receipt.json',receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k!='source_screenshots'},indent=2))


if __name__=='__main__':
    main()
