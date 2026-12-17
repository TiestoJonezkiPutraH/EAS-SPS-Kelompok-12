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
set output 'results/figures/270_05_drift_ethanol.png'
set xlabel 'Batch'
set ylabel 'Offset drift (log respons)'
set xtics 1
plot for [s in '1 4 7 10 13 16'] 'results/uci270/drift_gas1.csv' using (column(2)==int(s)?column(1):1/0):4 w p pt 7 ps .8 title sprintf('S%d',int(s))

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
set output 'results/figures/270_05_drift_ethanol.pdf'
set xlabel 'Batch'
set ylabel 'Offset drift (log respons)'
set xtics 1
plot for [s in '1 4 7 10 13 16'] 'results/uci270/drift_gas1.csv' using (column(2)==int(s)?column(1):1/0):4 w p pt 7 ps .8 title sprintf('S%d',int(s))

set output
