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
set output 'results/figures/270_06_regression_loss.png'
set xlabel 'Epoch'
set ylabel 'Supervised loss (skala log konsentrasi)'
set logscale y
plot 'results/uci270/training_loss.csv' using (column(1)==1 && strcol(2) eq 'baseline'?column(3):1/0):4 w p pt 7 ps .45 lc rgb '#215a8c' title 'Etanol data-only', '' using (column(1)==1 && strcol(2) eq 'physics'?column(3):1/0):4 w p pt 5 ps .45 lc rgb '#c25828' title 'Etanol pandu fisika'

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
set output 'results/figures/270_06_regression_loss.pdf'
set xlabel 'Epoch'
set ylabel 'Supervised loss (skala log konsentrasi)'
set logscale y
plot 'results/uci270/training_loss.csv' using (column(1)==1 && strcol(2) eq 'baseline'?column(3):1/0):4 w p pt 7 ps .45 lc rgb '#215a8c' title 'Etanol data-only', '' using (column(1)==1 && strcol(2) eq 'physics'?column(3):1/0):4 w p pt 5 ps .45 lc rgb '#c25828' title 'Etanol pandu fisika'

set output
