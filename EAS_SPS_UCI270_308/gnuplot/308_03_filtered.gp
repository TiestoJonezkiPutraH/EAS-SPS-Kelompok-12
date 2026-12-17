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
set terminal pngcairo size 1100,850 enhanced font 'Liberation Sans,12'
set output 'results/figures/308_03_filtered.png'
set multiplot layout 2,1 margins 0.10,0.96,0.10,0.94 spacing 0.08,0.08
set ylabel 'Respons relatif'
set xlabel 'Waktu (s)'
plot 'results/uci308/filtered_sensor7.csv' using 1:2 w l lc rgb '#a2aab3' title 'Mentah S7', '' using 1:3 w l ls 3 title 'Median', '' using 1:4 w l ls 1 title 'LPF'
set ylabel 'Komponen cepat'
plot 'results/uci308/filtered_sensor7.csv' using 1:5 w l ls 2 title 'HPF'
unset multiplot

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
set terminal pdfcairo enhanced color size 7.59in,5.86in font 'Liberation Sans,10'
set output 'results/figures/308_03_filtered.pdf'
set multiplot layout 2,1 margins 0.10,0.96,0.10,0.94 spacing 0.08,0.08
set ylabel 'Respons relatif'
set xlabel 'Waktu (s)'
plot 'results/uci308/filtered_sensor7.csv' using 1:2 w l lc rgb '#a2aab3' title 'Mentah S7', '' using 1:3 w l ls 3 title 'Median', '' using 1:4 w l ls 1 title 'LPF'
set ylabel 'Komponen cepat'
plot 'results/uci308/filtered_sensor7.csv' using 1:5 w l ls 2 title 'HPF'
unset multiplot

set output
