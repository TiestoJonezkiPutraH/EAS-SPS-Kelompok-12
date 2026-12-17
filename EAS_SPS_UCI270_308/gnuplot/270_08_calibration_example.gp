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
set terminal pngcairo size 1300,550 enhanced font 'Liberation Sans,12'
set output 'results/figures/270_08_calibration_example.png'
set multiplot layout 1,2 margins 0.08,0.97,0.17,0.88 spacing 0.10,0.08
set xlabel 'ln konsentrasi (ppmv)'
set ylabel 'ln |Delta R|'
do for [b=1:2] {
  set title sprintf('Etanol S7, batch %d',b)
  plot 'results/uci270/calibration_ethanol_s7_example.csv' using (column(1)==b?column(3):1/0):4 w p ls 1 title 'Terukur', '' using (column(1)==b?column(3):1/0):5 w p ls 2 title 'Decoder'
}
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
set terminal pdfcairo enhanced color size 8.97in,3.79in font 'Liberation Sans,10'
set output 'results/figures/270_08_calibration_example.pdf'
set multiplot layout 1,2 margins 0.08,0.97,0.17,0.88 spacing 0.10,0.08
set xlabel 'ln konsentrasi (ppmv)'
set ylabel 'ln |Delta R|'
do for [b=1:2] {
  set title sprintf('Etanol S7, batch %d',b)
  plot 'results/uci270/calibration_ethanol_s7_example.csv' using (column(1)==b?column(3):1/0):4 w p ls 1 title 'Terukur', '' using (column(1)==b?column(3):1/0):5 w p ls 2 title 'Decoder'
}
unset multiplot

set output
