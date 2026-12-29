"""Japanese narration, English captions and shot list for the recorded experiment."""
from story import L,S,qual,fixed
from search import load,D

hook=S('hook',
 L('平地でいちばん速かったタイヤ。\n次の段差も、越えられると思いますか？','Our fastest tire on flat ground.\nWill it clear this next step?','へいちでいちばん速かったタイヤ。次の段差も、越えられると思いますか？','ask'),
 L('その前に、どんな形が勝つか、\n予想してみてください。','First, guess which shape won on the flat.'))
prior=S('initial',
 L('最初に作った、全部で320台。','Here are all 320 starting designs.','最初に作った、ぜんぶで、さんびゃくにじゅうだい。'),
 L('真円を1とする円形度は、\n最初から、真ん中でおよそ0.84。','On a scale where a circle scores one,\nthe starting median was already 0.84.','しんえんを、いちとする円形度は、最初から、真ん中でおよそ、ゼロテン、ハチヨン。'))
roundness=S('roundness',
 L('5回とも、初代のトップより、\n最後のトップのほうが丸くなりました。','In all five trials, the final winner\nwas rounder than the first winner.','ごかいとも、しょだいのトップより、最後のトップのほうが、丸くなりました。'),
 L('軸からふちまでの距離も、\n前よりそろっています。','The distance from axle to rim\nalso became more even.'))
table=S('scores',
 L('5回とも、親を選んで形を変えたほうが、\n遠くまで走れました。','Selection and mutation beat random search\nin all five trials.','ごかいとも、親を選んで形を変えたほうが、遠くまで走れました。'),
 L('でも、2回目をよく見てください。','But look closely at trial two.','でも、にかいめを、よく見てください。','live'),
 L('人間の正十二角形に、\nほんの6センチ、勝ってるんです。','It beats our regular dodecagon\nby just six centimeters.','人間の、せいじゅうにかっけいに、ほんの、ろくセンチ、勝ってるんです。'))
stability=S('stability',
 L('そこで、物理計算の時間の刻みを、\n半分にしてみました。','So we cut the physics time step in half.'),
 L('すると、逆に4センチ負けました。','Now it lost by four centimeters.','すると、逆に、よんセンチ、負けました。','live'),
 L('これだけ近いと、どちらが速いとは、\nまだ言い切れません。','With such a small gap,\nwe can’t call this one yet.'))
setup=S('stepStart',
 L('平地のトップ、真円に、初めての段差です。','The flat-road winner faces unseen steps.','へいちのトップ、しんえんに、初めての段差です。','live'),
 L('最後の高さは34センチ。\n越えられるでしょうか？','The last one is 34 centimeters high.\nCan it make it?','最後の高さは、さんじゅうよんセンチ。越えられるでしょうか？','ask'))
step=S('stepRace',
 L('まずは、ひとつ。','That’s one.','まずは、ひとつ。','live'),
 L('ふたつ目も、なんとかクリア。','It just makes the second.','ふたつめも、なんとかクリア。','live'),
 L('あっ、ここで止まった！','Oh! It’s stopped!','あっ、ここで止まった！','live'),duration=8)
detail=S('detail',
 L('横から、ゆっくり見てみましょう。','Let’s watch from the side in slow motion.','横から、ゆっくり見てみましょう。','slow'),
 L('前輪が、段差の角に当たります。','The front wheel hits the corner.','ぜんりんが、段差のかどに、当たります。'))
cause=S('cause',
 L('軸は、ほんの少ししか上がらず、\nまた、下に戻りました。','The axle barely rises\nand then drops back down.','じくは、ほんの少ししか上がらず、また、下に戻りました。'),
 L('この条件では、前輪を\n持ち上げきれなかったんです。','Under these conditions it couldn’t\nlift the front wheel over the step.','この条件では、ぜんりんを、持ち上げきれなかったんです。'))
stepRecords=S('stepsTable',
 L('8秒で、真円はおよそ14.32メートル。','After eight seconds the circle\nreached about 14.32 meters.','はちびょうで、しんえんは、およそ、じゅうよんてんさんにメートル。'),
 L('進化した5台も、真円には届きませんでした。','None of the five evolved cars caught it.','進化した、ごだいも、しんえんには、届きませんでした。'))
conclusion=S('conclusion',
 L('距離だけを競わせても、タイヤは丸に近づきました。','Even when scored only on distance,\nthe tires grew rounder.'),
 L('ただ、軸もモーターもないところから、\n車輪が生まれるかは、まだわかりません。','Whether wheels would emerge without\npreset axles and motors is still open.'))
end=S('end',
 L('次の実験は、脚です。','Next up, legs.','次の実験は、あしです。','live'),
 L('2本、4本、それとも6本？\n坂道で勝つのは、何本だと思いますか？','Two, four or six?\nHow many legs would win uphill?','にほん、よんほん、それとも、ろっぽん？　坂道で勝つのは、なんぼんだと思いますか？','ask'))
def episodes():
    q=load(D/'summary.json')
    assert q['representative']==6911 and round(q['vehicles']['circle']['steps'],2)==14.32
    return {
        'shortA':qual,
        'shortB':[setup,step,detail,cause,stepRecords],
        'main':[hook,*qual,*fixed[:3],prior,*fixed[3:9],roundness,*fixed[9:],table,stability,setup,step,detail,cause,stepRecords,conclusion,end]
    }
if __name__=='__main__':
    from narrate import say,SR
    for key,opts,lines in [setup,step,detail,cause,stepRecords,hook,prior,roundness,table,stability,conclusion,end]:
        ds=[round(len(say(t[2],t[3])[0])/SR,3) for t in lines]
        print(key,ds,sum(ds),flush=True)
