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
set terminal pngcairo size 1400,900 enhanced font 'Liberation Sans,12'
set output 'results/figures/308_p3_fit_104.png'
set multiplot layout 2,2 margins 0.08,0.96,0.10,0.91 spacing 0.10,0.13
set xlabel 'Waktu (s)'
set ylabel 'Respons normalisasi'
set key top right
do for [i in '1 7 10'] {
    j=int(i); set title sprintf('Sensor %d',j)
    plot 'results/uci308/p3_curves_104.csv' using 1:(column(j+2)) w l ls 1 title 'Aktual', '' using 1:(column(j+18)) w l ls 2 title 'PINN'
}
set title 'Masukan laten u(t)'
set ylabel 'Skala laten (K1=1)'
plot 'results/uci308/p3_curves_104.csv' using 1:2 w l ls 3 title 'Estimasi'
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
set terminal pdfcairo enhanced color size 9.66in,6.21in font 'Liberation Sans,10'
set output 'results/figures/308_p3_fit_104.pdf'
set multiplot layout 2,2 margins 0.08,0.96,0.10,0.91 spacing 0.10,0.13
set xlabel 'Waktu (s)'
set ylabel 'Respons normalisasi'
set key top right
do for [i in '1 7 10'] {
    j=int(i); set title sprintf('Sensor %d',j)
    plot 'results/uci308/p3_curves_104.csv' using 1:(column(j+2)) w l ls 1 title 'Aktual', '' using 1:(column(j+18)) w l ls 2 title 'PINN'
}
set title 'Masukan laten u(t)'
set ylabel 'Skala laten (K1=1)'
plot 'results/uci308/p3_curves_104.csv' using 1:2 w l ls 3 title 'Estimasi'
unset multiplot

set output
