#!/bin/zsh
# ЛР1 — обробка звукової інформації (аналог кроків Audacity, виконано через FFmpeg)
# Запуск: zsh process.sh
set -e
cd "${0:A:h}"
IN=input; OUT=output; FIG=figures
mkdir -p $OUT/tracks $FIG
FF() { ffmpeg -hide_banner -loglevel error -y "$@"; }

# --- Межі фрагментів мовлення (з silencedetect, секунди) ---
# частина:      1        2        3         4
S=(1.55  5.80  10.20 13.95)
E=(5.35  8.55  13.25 22.00)

# 1. Взяти аудіофайл; 2. Резервна копія
cp $IN/voice_original.m4a $OUT/01_voice_backup.m4a
FF -i $IN/voice_original.m4a -ar 48000 -ac 1 -c:a pcm_s16le $OUT/02_voice_raw.wav

# Очищення голосу: ФВЧ 80 Гц (гул), усунення кліпування, шумозаглушення
# (спектральне + шумовий гейт у паузах), підсилення +1 дБ і лімітер -1.5 дБFS
FF -i $OUT/02_voice_raw.wav -af "highpass=f=80,adeclip,afftdn=nr=24:nf=-50,agate=threshold=0.01:ratio=4:range=0.1:attack=5:release=150,volume=1dB,alimiter=limit=0.84:level=false" \
    -ar 48000 -c:a pcm_s16le $OUT/03_voice_clean.wav

# 5. Редагування розповіді: вирізаємо фрагменти мовлення, прибираємо зайву тишу
#    між ними (довгі паузи 1–2 с скорочуються до 0.6 с) і тишу на початку/в кінці
for i in 1 2 3 4; do
  D=$(( ${E[$i]} - ${S[$i]} ))
  FF -ss ${S[$i]} -t $D -i $OUT/03_voice_clean.wav \
      -af "afade=t=in:d=0.03,afade=t=out:st=$(( D - 0.05 )):d=0.05" \
      $OUT/tracks/part$i.wav
done
FF -f lavfi -t 0.6 -i anullsrc=r=48000:cl=mono -c:a pcm_s16le $OUT/gap.wav

# 3. Врізка: між частиною 1 (вступ) і рештою вставляємо музичну перебивку 2.5 с
FF -ss 13 -t 2.5 -i $IN/vivaldi_spring.flac -ac 1 -ar 48000 \
    -af "volume=-6dB,afade=t=in:d=0.3,afade=t=out:st=1.8:d=0.7" -c:a pcm_s16le $OUT/sting.wav
cat > $OUT/concat.txt <<EOF
file 'tracks/part1.wav'
file 'gap.wav'
file 'sting.wav'
file 'gap.wav'
file 'tracks/part2.wav'
file 'gap.wav'
file 'tracks/part3.wav'
file 'gap.wav'
file 'tracks/part4.wav'
EOF
FF -f concat -safe 0 -i $OUT/concat.txt -c:a pcm_s16le $OUT/04_voice_edited.wav
VDUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT/04_voice_edited.wav)

# 6–8. Фонова музика: інтро 3 с на повній гучності, далі музика опускається під голос
#      (-20 дБ відносно голосу), після мовлення піднімається і плавно затухає 4 с
INTRO=3; OUTRO=5
TOTAL=$(( INTRO + VDUR + OUTRO ))
FF -ss 0 -t $TOTAL -i $IN/vivaldi_spring.flac -ar 48000 -ac 2 \
    -af "volume='if(lt(t,$INTRO),0.55,if(lt(t,$INTRO+0.8),0.55-(t-$INTRO)/0.8*0.47,if(lt(t,$INTRO+$VDUR),0.08,min(0.4,0.08+(t-$INTRO-$VDUR)/1.0*0.32))))':eval=frame,afade=t=in:d=1.5,afade=t=out:st=$(( TOTAL - 4 )):d=4" \
    -c:a pcm_s16le $OUT/05_music_bed.wav
FF -i $OUT/04_voice_edited.wav -i $OUT/05_music_bed.wav -filter_complex \
    "[0:a]adelay=${INTRO}s:all=1,aformat=channel_layouts=stereo,apad[v];[v][1:a]amix=inputs=2:duration=shortest:normalize=0,volume=1dB,alimiter=limit=0.89:level=false[m]" \
    -map "[m]" -ar 48000 -c:a pcm_s16le $OUT/06_mix.wav

# 9. Експорт підсумкового файлу (для здачі в Moodle — MP3)
FF -i $OUT/06_mix.wav -c:a libmp3lame -b:a 192k -id3v2_version 3 \
    -metadata title="ЛР1 ММС — оповідь з фоновою музикою" -metadata artist="Ткач Л. Я., ПЗПІ-23-5" \
    $OUT/LR1_final.mp3

# 10–11. Звуковий цикл: музична фраза Вівальді, повторена 4 рази.
#        На межах фрагмента — мікро-фейди 5 мс, щоб на стиках не було клацань
#        (аналог прив'язки до точки перетину нуля в Audacity)
FF -ss 0.53 -t 4.15 -i $IN/vivaldi_spring.flac -ar 48000 \
    -af "afade=t=in:d=0.005,afade=t=out:st=4.145:d=0.005" -c:a pcm_s16le $OUT/loop_segment.wav
FF -stream_loop 3 -i $OUT/loop_segment.wav -c:a pcm_s16le $OUT/07_loop.wav
FF -i $OUT/07_loop.wav -c:a libmp3lame -b:a 192k $OUT/LR1_loop.mp3

# 12–13. Розбиття запису на окремі доріжки за мітками та експорт кожної
for i in 1 2 3 4; do
  FF -i $OUT/tracks/part$i.wav -ar 48000 -c:a libmp3lame -b:a 192k \
      -metadata title="Частина $i" -metadata track="$i/4" $OUT/tracks/track_0$i.mp3
done

# --- Ілюстрації для звіту ---
for f in 02_voice_raw 03_voice_clean 04_voice_edited 06_mix 07_loop; do
  FF -i $OUT/$f.wav -filter_complex "aformat=channel_layouts=mono,showwavespic=s=1600x300:colors=0x2b6cb0:scale=lin" -frames:v 1 $FIG/wave_$f.png
done
for f in 02_voice_raw 03_voice_clean 06_mix; do
  FF -i $OUT/$f.wav -lavfi "showspectrumpic=s=1400x500:legend=1:color=intensity:scale=log:fscale=lin" $FIG/spec_$f.png
done

rm -f $OUT/gap.wav $OUT/concat.txt
echo "voice edited: ${VDUR}s, total mix: ${TOTAL}s"
ls -la $OUT $OUT/tracks $FIG
