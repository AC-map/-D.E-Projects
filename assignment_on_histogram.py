import random
import matplotlib.pyplot as plt
import numpy as np
#A Histogram shows frequency distribution, it shows the number of observation within each interval
x = np.random.normal(40,10,90)
# A list of colours
colors = ['red','gold','seagreen','royalblue','yellow','cyan','#ffbf00','hotpink','purple']
counts,bins,patches = plt.hist(x,bins = 10,ec = "black")
#Using a for loop to iterate over the items
for i,(count,patch,bin) in enumerate(zip(counts,patches,bins)):
    patch.set_facecolor(colors[i%len(colors)])
plt.title("A graph showing time and temperature" )
plt.xlabel("Time")
plt.ylabel("Temperature")
plt.show()
