def line(jp,en,spoken=None,tone='plain'):
    return (jp,en,spoken or jp.replace('\n',''),tone)
def scene(key,*lines,**opts): return (key,opts,lines)
L,S=line,scene
qual=[
    S('qualStart',
      L('三角、四角、それとも丸？','Triangle, square, or circle?',tone='ask'),
      L('8秒で、いちばん遠くへ行くのは？','Which goes farthest in eight seconds?','はちびょうで、いちばん遠くへ行くのは？','ask'),
      L('よーい、スタート！','Ready, go!','よーい、スタート！','live')),
    S('qualRace',
      L('あれ？ 三角と四角、\nその場で揺れてる。','Wait! The triangle and the square\nare rocking in place.','あれ？　三角と四角、その場で揺れてる。','live'),
      L('一方、丸はどんどん\n進んでいきます。','Meanwhile, the circle keeps rolling.','一方、丸はどんどん進んでいきます。','live'),
      duration=8),
    S('qualEnd',
      L('真円は、8秒で24.29メートル。','The circle travels 24.29 meters\nin eight seconds.','しんえんは、はちびょうで、にじゅうよんてんにきゅうメートル。'),
      L('角を越えるのって、\n意外と大変なんです。','Tipping over a corner takes\nmore effort than you might think.','かどを越えるのって、意外と大変なんです。')),
]
