set encoding utf8
set datafile separator ','
set datafile missing 'NaN'
set border lw 0.8
set grid ytics lc rgb '#d9dfe5'
set key opaque font ',10'
set tics font ',10'
set xlabel font ',12'
set ylabel font ',12'
set title font ',13'
set style line 1 lc rgb '#215a8c' lw 2 pt 7 ps .7
set style line 2 lc rgb '#c25828' lw 2 pt 5 ps .7
set style line 3 lc rgb '#19816f' lw 2 pt 9 ps .7
set style line 4 lc rgb '#8c5aa7' lw 1.5 pt 11 ps .7
set terminal pngcairo size 1100,650 enhanced font 'Liberation Sans,12'
set output 'results/figures/308_06_desimasi.png'
set xlabel 'Waktu (s)'
set ylabel 'Respons relatif S7'
set xrange [40:90]
plot 'results/uci308/filtered_sensor7.csv' using 1:3 w l lc rgb '#94a3b8' title '25 Hz', 'results/uci308/decimated_sensor7.csv' using 1:2 w lp ls 1 title '5 Hz'

set output
reset
set encoding utf8
set datafile separator ','
set datafile missing 'NaN'
set border lw 0.8
set grid ytics lc rgb '#d9dfe5'
set key opaque font ',10'
set tics font ',10'
set xlabel font ',12'
set ylabel font ',12'
set title font ',13'
set style line 1 lc rgb '#215a8c' lw 2 pt 7 ps .7
set style line 2 lc rgb '#c25828' lw 2 pt 5 ps .7
set style line 3 lc rgb '#19816f' lw 2 pt 9 ps .7
set style line 4 lc rgb '#8c5aa7' lw 1.5 pt 11 ps .7
set terminal pdfcairo enhanced color size 7.59in,4.48in font 'Liberation Sans,10'
set output 'results/figures/308_06_desimasi.pdf'
set xlabel 'Waktu (s)'
set ylabel 'Respons relatif S7'
set xrange [40:90]
plot 'results/uci308/filtered_sensor7.csv' using 1:3 w l lc rgb '#94a3b8' title '25 Hz', 'results/uci308/decimated_sensor7.csv' using 1:2 w lp ls 1 title '5 Hz'

set output
