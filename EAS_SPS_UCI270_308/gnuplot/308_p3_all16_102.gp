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
set terminal pngcairo size 1600,1300 enhanced font 'Liberation Sans,12'
set output 'results/figures/308_p3_all16_102.png'
set multiplot layout 4,4 margins 0.08,0.97,0.08,0.91 spacing 0.045,0.075 title 'Respons normalisasi: biru = aktual, jingga = PINN'
set xlabel 'Waktu (s)'
set xrange [0:300]
set ylabel ''
set key off
do for [j=1:16] {
    set title sprintf('S%d',j)
    plot 'results/uci308/p3_curves_102.csv' using 1:(column(j+2)) w l ls 1, '' using 1:(column(j+18)) w l ls 2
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
set terminal pdfcairo enhanced color size 11.03in,8.97in font 'Liberation Sans,10'
set output 'results/figures/308_p3_all16_102.pdf'
set multiplot layout 4,4 margins 0.08,0.97,0.08,0.91 spacing 0.045,0.075 title 'Respons normalisasi: biru = aktual, jingga = PINN'
set xlabel 'Waktu (s)'
set xrange [0:300]
set ylabel ''
set key off
do for [j=1:16] {
    set title sprintf('S%d',j)
    plot 'results/uci308/p3_curves_102.csv' using 1:(column(j+2)) w l ls 1, '' using 1:(column(j+18)) w l ls 2
}
unset multiplot

set output
