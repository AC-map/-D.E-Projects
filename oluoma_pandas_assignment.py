#Question 1

'''Create a Pandas Series from a list of temperatures: 22, 25, 30, 28, 35, 32, 33 and label the indexes as Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday and specify the data type to be float32.

Display the series.'''
import pandas as pd
#Data type float32
temperatures = [22,25,30,28,35,32,33]
index = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
pand_1 = pd.Series(temperatures,index = index)
#Converting the pandas series from int64 to float32
print(pand_1.astype("float32"))

#Question 2
'''Construct a Pandas Series with 20 numbers from 100 to 150 and create an index from 1- 20 using the np.arange function. Specify the data type to be of float64.'''
from numpy import random
import numpy as np
import pandas as pd
num = np.random.randint(100,150,size =(20))
pand_2 = np.arange(1,21)
pand_2a = pd.Series(num,index = pand_2)
print(pand_2)
print(pand_2a)
print(pand_2a.astype("float64"))

#Question 3
'''Create a pandas DataFrame with 10 rows with the following columns:

- Name (random names with your name being the first)

- State

- Age

- Weight (in kg)

- Gender


Display the DataFrame'''
pand_3 = {'Name':
        ["Oluomachi","Nkechi","Queen","Obinna","Onyekachi","Emeka","Akachi","Victor","Yemi","Ikechi"],
        'State':
        ["Abia","Imo","Anambra","Ebonyi","Enugu","Abia","Imo","Enugu","Ogun","Abia"],
        'Age': 
        [29,34,25,56,27,29,21,16,17,18],
        'Weight(kg)':
        [50,90,40,67,88,105,84,116,114,89],
        'Gender':
        ["F","F","F","M","M","M","F","M","M","M"]
        }
pand_3 = pd.DataFrame(pand_3)
print(pand_3)

#Question 4
'''For the above DataFrame, write code to print its shape, columns, and the data type of each column.'''
#To find the shape
pand_3.shape
print(pand_3.shape)
#To find the columns
pand_3.columns
print(pand_3.columns)
#To find the datatype of each column
pand_3.dtypes
print(pand_3.dtypes)

#Question 5
'''Add a new column occupation to the DataFrame you created.'''
pand_4 = {'occupation':["Data Engineer","Teacher","Lawyer","Nurse","Doctor","Agriculturist","Businessman","Chef","Mechanic","Clergy"]}
pand_4 = pd.DataFrame(pand_4)
print(pand_3.join(pand_4))

#Question 6
'''Create two Series, A and B, containing the numbers 1 - 5 and 6 - 10 respectively. Compute the sum, difference (B-A), and product of A and B.'''

#Creating two series
A = pd.Series([1,2,3,4,5])
B = pd.Series([6,7,8,9,10])
#Adding the two series
add_1 = A + B
print(add_1)
#Finding the difference
diff_1 = B - A
print(diff_1)
#Finding the product
prod_1 = A * B
print(prod_1)

#Question 8 
'''Lists 10 attributes/methods of a DataFrame (don't include the ones we talked about in class).'''
1. # empty
2. #values
3. #df.describe
4. #df.apply
5. #df.groupby
6. #df.abs()
7.#corr()
8.#cov()
9. #df.sort_values
10.#astype()

#Question 9

#Highlight 3 differences between a Series and DataFrame

'''Pandas series is a one dimensional array while dataframe is a two dimensional array'''
'''The elements in a pandas series is homogenous i.e., it can hold only one data type while elements in dataframe can be heterogenous'''
'''Pandas series are immutable while dataframe is mutable'''

#Question 10
'''List two key points you learnt in week 5 classes'''
1. # I learnt how to create different dimensional arrays(1D,2D and 3D)
2. # I also learnt how to do some calculations in numpy arrays.















