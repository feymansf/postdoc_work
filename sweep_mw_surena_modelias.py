import os
from time import sleep
import numpy as np
from matplotlib import pyplot as plt
from Swabian import TimeTagger
from pathlib import Path
from datetime import datetime
from scipy.optimize import curve_fit

DATA_ROOT = Path("/home/abi-akar/data")

now = datetime.now()
month_name = now.strftime("%Y-%m")
day_name   = now.strftime("%d")
time_name  = datetime.now().strftime("%Y-%m-%d_%H%M_%S")

run_dir = DATA_ROOT / month_name / day_name
run_dir.mkdir(parents=True, exist_ok=True)


# Create a TimeTagger instance to control your hardware
tagger = TimeTagger.createTimeTagger()

# Create an instance of the Counter measurement class. It will start acquiring data immediately.
counter = TimeTagger.Counter(tagger=tagger, channels=[1], binwidth=int(10000000000), n_values=1)

# After waiting two times for 0.5 s, the 1000 values should be filled
sleep(.5)

# Data is retrieved by calling the method "getData" on the measurement class.

os.system('/home/abi-akar/ook_project/pyadf435x/adf435xctl --output-power 5')
sleep(0.5)
os.system('/home/abi-akar/ook_project/pyadf435x/adf435xctl --vco-powerdown enable')
sleep(0.5)
os.system('/home/abi-akar/ook_project/pyadf435x/adf435xctl --freq 2000')


x = 0
freq0 = 2700 
main_data = []
Frequency_step = 2  #MHz
Points_number = 500
freqs = []

for i in range(Points_number):
	freq = freq + Frequency_step
	command = '/home/abi-akar/ook_project/bin/adf435xctl --freq ' + str(freq)
        sleep(0.04)
        print(freq)
        os.system(command)
        sleep(0.025)
        data = counter.getData()
        data = np.average(data)
        main_data.append(data)
	freqs.append(freq)




os.system('/home/abi-akar/ook_project/bin/adf435xctl --vco-powerdown enable')

#freqs = np.arange(freq0, freq0 + len(main_data))  # MHz

###### fitting the data and plot and printing the best values (data,fit)

def simple_gauss(f, f0, w, c, plmax):
    return plmax*(1-c*np.exp(-0.5*((f-f0)/w)**2))


######### initial parameters
freqs_fit = np.linspace(freqs[0], Freqs[-1],1000)
p0 = [np.argmin(main_data),4.5,0.17,np.max(main_data)]
popt0, perr0 =  curve_fit(simple_gauss,freqs,main_data,p0)
Fit = simple_gauss(freqs_fit,*popt0)
"hello"
a,b,c,d = popt0

################## plot

plt.figure()
plt.plot(freqs_fit, main_data,'.',label='odmr data')
plt.plot(freqs_fit, main_data,'.',label='odmr data')
plt.xlabel('Frequency (MHz)')
plt.ylabel('Count')
plt.title(
    f"Fit parameters: "
    f"f0 = {a:.2e}, "
    f"width = {b:.2e}, "
    f"contrast = {c:.2e}"
    f"MaxPL = {d:.2e}"

)
plt.legend()
plt.show()

plt.savefig(run_dir / f"ODMR_{time_name}.png")

np.savetxt(run_dir / f"PL_{time_name}.txt", main_data)
np.savetxt(run_dir / f"Frequency_{time_name}.txt", freqs)


