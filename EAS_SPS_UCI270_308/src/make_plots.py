"""Generate .gp files and execute GNUplot for publication figures."""
import os, subprocess, shutil, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'gnuplot'; F=ROOT/'results/figures'
G.mkdir(exist_ok=True); F.mkdir(parents=True,exist_ok=True)
P='results/uci308/'; B='results/uci270/'
styles="""set encoding utf8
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
"""
def plot(name,body,w=1100,h=650):
    path=G/(name+'.gp')
    script=styles+f"set terminal pngcairo size {w},{h} enhanced font 'Liberation Sans,12'\nset output 'results/figures/{name}.png'\n"+body+"\nset output\n"
    # PDF vector output requires repeating body; reset ensures no inherited axis state
    script+="reset\n"+styles+f"set terminal pdfcairo enhanced color size {w/145:.2f}in,{h/145:.2f}in font 'Liberation Sans,10'\nset output 'results/figures/{name}.pdf'\n"+body+"\nset output\n"
    path.write_text(script,encoding='utf-8')
    return path
paths=[]
paths.append(plot('308_01_dft',f"""set xlabel 'Frekuensi (Hz)'
set ylabel 'Magnitudo ternormalisasi'
set xrange [0.025:0.3]
set logscale y
set yrange [0.0001:2]
plot '{P}dft.csv' using 1:2 with lines ls 1 title 'Rerata 16 sensor', '{P}harmonics.csv' using 3:4 with points ls 2 title 'H1–H3'
"""))
paths.append(plot('308_02_butterworth',f"""set xlabel 'Frekuensi (Hz)'
set ylabel 'Magnitudo'
set xrange [0:0.2]
set yrange [0:1.05]
plot '{P}filter_response.csv' using 1:4 w l ls 1 title 'LPF 0.01 Hz (fasa nol)', '' using 1:5 w l ls 2 title 'HPF 0.07 Hz (fasa nol)'
"""))
paths.append(plot('308_03_filtered',f"""set multiplot layout 2,1 margins 0.10,0.96,0.10,0.94 spacing 0.08,0.08
set ylabel 'Respons relatif'
set xlabel 'Waktu (s)'
plot '{P}filtered_sensor7.csv' using 1:2 w l lc rgb '#a2aab3' title 'Mentah S7', '' using 1:3 w l ls 3 title 'Median', '' using 1:4 w l ls 1 title 'LPF'
set ylabel 'Komponen cepat'
plot '{P}filtered_sensor7.csv' using 1:5 w l ls 2 title 'HPF'
unset multiplot
""",1100,850))
paths.append(plot('308_04_alf_ahf',f"""set multiplot layout 1,2 margins 0.08,0.97,0.17,0.92 spacing 0.12,0.08
set xlabel 'Siklus'
set xrange [1:13]
set xtics 2
set ylabel 'Alf'
plot '{P}features_sensor7.csv' using 2:4 w lp ls 1 title 'Rekonstruksi', '' using 2:5 w lp ls 2 title 'Referensi'
set ylabel 'Ahf'
plot '{P}features_sensor7.csv' using 2:6 w lp ls 1 title 'Rekonstruksi', '' using 2:7 w lp ls 2 title 'Referensi'
unset multiplot
""",1300,540))
paths.append(plot('308_05_antialias',f"""set xlabel 'Frekuensi (Hz)'
set ylabel 'Magnitudo (dB)'
set yrange [-120:5]
set arrow from 2.5,-120 to 2.5,5 nohead dt 2 lc rgb '#c25828'
set label 'Nyquist baru 2.5 Hz' at 2.8,-15
plot '{P}antialias_response.csv' using 1:2 w l ls 1 title 'FIR Hamming, 161 tap'
"""))
paths.append(plot('308_06_desimasi',f"""set xlabel 'Waktu (s)'
set ylabel 'Respons relatif S7'
set xrange [40:90]
plot '{P}filtered_sensor7.csv' using 1:3 w l lc rgb '#94a3b8' title '25 Hz', '{P}decimated_sensor7.csv' using 1:2 w lp ls 1 title '5 Hz'
"""))
for exp in [102,103,104]:
    paths.append(plot(f'308_p3_fit_{exp}',f"""set multiplot layout 2,2 margins 0.08,0.96,0.10,0.91 spacing 0.10,0.13
set xlabel 'Waktu (s)'
set ylabel 'Respons normalisasi'
set key top right
do for [i in '1 7 10'] {{
    j=int(i); set title sprintf('Sensor %d',j)
    plot '{P}p3_curves_{exp}.csv' using 1:(column(j+2)) w l ls 1 title 'Aktual', '' using 1:(column(j+18)) w l ls 2 title 'PINN'
}}
set title 'Masukan laten u(t)'
set ylabel 'Skala laten (K1=1)'
plot '{P}p3_curves_{exp}.csv' using 1:2 w l ls 3 title 'Estimasi'
unset multiplot
""",1400,900))
    paths.append(plot(f'308_p3_all16_{exp}',f"""set multiplot layout 4,4 margins 0.08,0.97,0.08,0.91 spacing 0.045,0.075 title 'Respons normalisasi: biru = aktual, jingga = PINN'
set xlabel 'Waktu (s)'
set xrange [0:300]
set ylabel ''
set key off
do for [j=1:16] {{
    set title sprintf('S%d',j)
    plot '{P}p3_curves_{exp}.csv' using 1:(column(j+2)) w l ls 1, '' using 1:(column(j+18)) w l ls 2
}}
unset multiplot
""",1600,1300))
    paths.append(plot(f'308_p3_freq_{exp}',f"""set multiplot layout 1,2 margins 0.08,0.97,0.17,0.92 spacing 0.10,0.08
set xlabel 'Sensor'
set xrange [0.5:16.5]
set xtics 2
set ylabel 'Rasio amplitudo'
plot '{P}p3_parameters_{exp}.csv' using 1:6 w lp ls 1 title 'Terukur', '' using 1:7 w lp ls 2 title 'Teori ODE'
set ylabel 'Fase (rad)'
plot '{P}p3_parameters_{exp}.csv' using 1:8 w lp ls 1 title 'Terukur', '' using 1:9 w lp ls 2 title 'Teori ODE'
unset multiplot
""",1300,550))
paths.append(plot('308_p3_loss',f"""set logscale y
set xlabel 'Epoch'
set ylabel 'Total loss'
plot '{P}p3_loss_102.csv' using 1:4 w l ls 1 title 'Etanol', '{P}p3_loss_103.csv' using 1:4 w l ls 2 title 'Aseton', '{P}p3_loss_104.csv' using 1:4 w l ls 3 title 'Campuran'
"""))
paths.append(plot('308_p3_tau_cv',f"""set multiplot layout 1,2 margins 0.08,0.97,0.17,0.92 spacing 0.10,0.08
set xlabel 'Sensor'
set xrange [0.5:16.5]
set xtics 2
set ylabel 'Konstanta waktu (s)'
plot '{P}p3_tau_cv.csv' using 1:2 w lp ls 1 title 'Etanol', '' using 1:3 w lp ls 2 title 'Aseton', '' using 1:4 w lp ls 3 title 'Campuran'
set ylabel 'CV (%)'
plot '{P}p3_tau_cv.csv' using 1:5 w lp ls 4 title 'Antarsampel'
unset multiplot
""",1300,550))
paths.append(plot('308_p3_tau_sensitivity',f"""set xlabel 'Sensor'
set ylabel 'Konstanta waktu (s)'
set xrange [0.5:16.5]
set xtics 2
plot '{P}p3_tau_min_sensitivity.csv' using 1:2 w lp ls 1 title 'tau minimum 0.2 s', '' using 1:3 w lp ls 2 title 'tau minimum 2 s'
"""))
paths.append(plot('270_01_ema_tau',f"""set xlabel 'Alpha'
set ylabel 'Konstanta waktu (sampel)'
set logscale xy
plot '{B}ema_tau.csv' using 1:2 w lp ls 1 title 'EMA'
"""))
paths.append(plot('270_02_ema_gap',f"""set xlabel 'Alpha'
set ylabel 'Median gap relatif'
set logscale x
plot '{B}ema_gap.csv' using (strcol(1) eq 'rise' ? column(2):1/0):3 w lp ls 1 title 'Rise', '' using (strcol(1) eq 'fall' ? column(2):1/0):3 w lp ls 2 title 'Fall'
"""))
paths.append(plot('270_03_rmse_batch',f"""set xlabel 'Batch'
set ylabel 'RMSE relatif (%)'
set xrange [2.5:10.5]
set xtics 1
plot '{B}rmse_by_batch.csv' using 1:(100*$7) w lp ls 1 title 'Data-only', '' using 1:(100*$8) w lp ls 2 title 'Pandu fisika'
"""))
paths.append(plot('270_04_actual_prediction',f"""set xlabel 'Konsentrasi aktual (ppmv)'
set ylabel 'Konsentrasi estimasi (ppmv)'
set logscale xy
set xrange [1:2000]
set yrange [0.003:2000]
plot x lc rgb '#555555' dt 2 title 'Ideal', '{B}predictions_heldout.csv' using 4:6 w p pt 7 ps .22 lc rgb '#215a8c' title 'Data-only', '' using 4:7 w p pt 5 ps .22 lc rgb '#c25828' title 'Pandu fisika'
"""))
paths.append(plot('270_05_drift_ethanol',f"""set xlabel 'Batch'
set ylabel 'Offset drift (log respons)'
set xtics 1
plot for [s in '1 4 7 10 13 16'] '{B}drift_gas1.csv' using (column(2)==int(s)?column(1):1/0):4 w p pt 7 ps .8 title sprintf('S%d',int(s))
"""))
paths.append(plot('270_06_regression_loss',f"""set xlabel 'Epoch'
set ylabel 'Supervised loss (skala log konsentrasi)'
set logscale y
plot '{B}training_loss.csv' using (column(1)==1 && strcol(2) eq 'baseline'?column(3):1/0):4 w p pt 7 ps .45 lc rgb '#215a8c' title 'Etanol data-only', '' using (column(1)==1 && strcol(2) eq 'physics'?column(3):1/0):4 w p pt 5 ps .45 lc rgb '#c25828' title 'Etanol pandu fisika'
"""))
paths.append(plot('270_07_power_law',f"""set xlabel 'Sensor'
set ylabel 'Eksponen hukum pangkat beta'
set xrange [0.5:16.5]
set xtics 2
plot for [g=1:6] sprintf('{B}calibration_gas%d.csv',g) using 1:5 w lp pt g title sprintf('Gas %d',g)
"""))
paths.append(plot('270_08_calibration_example',f"""set multiplot layout 1,2 margins 0.08,0.97,0.17,0.88 spacing 0.10,0.08
set xlabel 'ln konsentrasi (ppmv)'
set ylabel 'ln |Delta R|'
do for [b=1:2] {{
  set title sprintf('Etanol S7, batch %d',b)
  plot '{B}calibration_ethanol_s7_example.csv' using (column(1)==b?column(3):1/0):4 w p ls 1 title 'Terukur', '' using (column(1)==b?column(3):1/0):5 w p ls 2 title 'Decoder'
}}
unset multiplot
""",1300,550))
exe=os.environ.get('GNUPLOT') or shutil.which('gnuplot')
if not exe:
    print('File .gp dibuat. Instal Gnuplot atau set GNUPLOT untuk menghasilkan PNG/PDF.');sys.exit(1)
for p in paths:
    subprocess.run([exe,str(p)],cwd=ROOT,check=True)
    print(p.stem,flush=True)
