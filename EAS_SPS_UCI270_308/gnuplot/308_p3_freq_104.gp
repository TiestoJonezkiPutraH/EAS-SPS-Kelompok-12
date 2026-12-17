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
set output 'results/figures/308_p3_freq_104.png'
set multiplot layout 1,2 margins 0.08,0.97,0.17,0.92 spacing 0.10,0.08
set xlabel 'Sensor'
set xrange [0.5:16.5]
set xtics 2
set ylabel 'Rasio amplitudo'
plot 'results/uci308/p3_parameters_104.csv' using 1:6 w lp ls 1 title 'Terukur', '' using 1:7 w lp ls 2 title 'Teori ODE'
set ylabel 'Fase (rad)'
plot 'results/uci308/p3_parameters_104.csv' using 1:8 w lp ls 1 title 'Terukur', '' using 1:9 w lp ls 2 title 'Teori ODE'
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
set output 'results/figures/308_p3_freq_104.pdf'
set multiplot layout 1,2 margins 0.08,0.97,0.17,0.92 spacing 0.10,0.08
set xlabel 'Sensor'
set xrange [0.5:16.5]
set xtics 2
set ylabel 'Rasio amplitudo'
plot 'results/uci308/p3_parameters_104.csv' using 1:6 w lp ls 1 title 'Terukur', '' using 1:7 w lp ls 2 title 'Teori ODE'
set ylabel 'Fase (rad)'
plot 'results/uci308/p3_parameters_104.csv' using 1:8 w lp ls 1 title 'Terukur', '' using 1:9 w lp ls 2 title 'Teori ODE'
unset multiplot

set output
