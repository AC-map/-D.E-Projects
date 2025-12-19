import matplotlib.pyplot as plt
import numpy as np
import random

# xpoints = np.array([0,6])
# ypoints = np.array([0,250])
# plt.plot(xpoints,ypoints)
# plt.show()


# xpoints = np.array([0,5])
# ypoints = np.array([0,25])
# plt.plot(xpoints,ypoints)
# plt.show()

# xpoints = np.array([1,8])
# ypoints = np.array([3,10])

# plt.plot(xpoints,ypoints)
# plt.show()
'''Python generated x points by default'''
# ypoints = np.array([3,8,1,10])
# plt.plot(ypoints,marker = '*')
# plt.show()
#Is stands for linstyle,it is used for dotted lines
# ypoints = np.array([3,8,1,10]) #ms means marker's size,mfc = marker face colour
# plt.plot(ypoints,marker = "o",ls = ":",c = "red",ms = 20,mec = "hotpink",mfc ="hotpink",linewidth = '20.5')
# plt.show()
# y1 = np.array([3,8,1,10])
# y2 = np.array([6,2,7,11])
# plt.plot(y1)
# plt.plot(y2)
# plt.show() #In this graph, the x and y axis got the default values (0,1,2,3)

# x1 = np.array([0,1,2,3])
# y1 = np.array([3,8,1,10])
# x2 = np.array([0,1,2,3])
# y2 = np.array([6,2,7,11])

# plt.plot(x1,y1,marker = 'o',c="red",mec= "blue",)
# plt.plot(x2,y2,marker = "+",c = "yellow",mec = "r")
# plt.xlabel("Time")
# plt.ylabel("Temperature")
# plt.title("A graph showing time and temperature")
# plt.show()

# x = np.array([80,85,90,95,100,105,110,115,120,125])
# y = np.array([240,250,260,270,280,290,300,310,320,330])

# font1 = {'family':'serif','color':'blue','size':20}
# font2 = {'family':'serif','color':'darkred','size':15}

# plt.title("Sports Watch Data",loc = 'left', fontdict = font1)
# plt.xlabel("Average Pulse", fontdict = font2)
# plt.ylabel("Calorie Burnage", fontdict = font2)
# plt.plot(x, y)
# plt.title("Sports Watch Data")
# plt.xlabel("Average Pulse")
# plt.ylabel("Calorie Burnage")

# plt.plot(x,y)
# plt.grid()

# plt.show()

x = np.array([5,7,8,7,2,17,2,9,4,11,12,9,6])
y = np.array([99,86,87,88,111,86,103,87,94,78,77,85,86])

# plt.scatter(x, y)
# # plt.show()
# # plt.title("A graph of temperature and time")
# # plt.xlabel("Temperature")
# # plt.ylabel("Time")
# x = np.array([2,2,8,1,15,8,12,9,7,3,11,4,7,14,12])
# y = np.array([100,105,84,105,90,99,90,95,94,100,79,112,91,80,85])
# plt.scatter(x,y)
# plt.show()
# A bar chart
# plt.bar(x,y, color = "#4CAF50",width = .25)

# plt.show()


#A Histogram shows frequency distribution, it shows the number of observation within each interval
x = np.random.normal(170,10,250)
# A list of colours
colors = ['red','gold','seagreen','royalblue','yellow','cyan','#ffbf00','gold','aqua']
counts,bins,patches = plt.hist(x,bins = 10,color = "yellow")
#Using a for loop to iterate over the items
for i,(count,patch,bin) in enumerate(zip(counts,patches,bins)):
    patch.set_facecolor(colors[i%len(colors)])

plt.show()








