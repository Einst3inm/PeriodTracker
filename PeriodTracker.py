"""
Einstein Mwase
An Entry-Level Period Tracker
authored by an entry level python coder
"""

#I, the author of this Period Tracker, am a man writing code that should primarily be used by a woman. 
#I am venturing into a realm I have no personal experience with. 
#Nonetheless, I am going to teach myself how to traditionally of period, then write code to automate this process. 
#If I do this right, this code will be proof that I can adapt to unfamiliar concepts and create automated solutions for them.

#This codes shall:
#1) Use Simple Control Flow i.e. it shall use no recursions (functions that call themselves)
#2) Limit all loops to a fixed upper bound (an integer)
#3) Limit the size of a function
    #a) A function should do one task
    #b) A function should not exceed 60 lines of code 
#4) Declare variables as they are used at the lowest possible scope (Hide Variables/data)
#5) Check Return Values for non-void values
#6) Avoid using global variables

from numpy import average

def convertDatetoJD(Date):
    """Convert a date in the format of "YYYY-MM-DD" to a Julian Date (JD) number.
    From my AeroSpace Experince, this is the easiest way I could think of converting a date in to a number I can work with.
    Check Orbits MATLAB code for JD function and convert it to python."""

    #Date = split into year, month and day 
    #Use year, month and day to calculate JD using the formula from Orbits MATLAB code.

    return None #(Return the JD number)

def numLinExtOrInterPol(num1: int, num2: int, den1: int, den2: int, denX: int):
    """Figure out if input needs linear interpolation or extrapolation, 
    then return the unknown numerator.
    
    Where:
    num1 = first numerator
    num2 = second numerator
    numX = numerator to be found    
    den1 = first denominator
    den2 = second denominator
    denX = numX's denominator
    """
    if den1 == den2 and den1 == denX and den2 == denX:
        raise ValueError("The denominators cannot be equal.")
    elif num1 == num2:
        raise ValueError("The numerators cannot be equal.")

    zz1 = (num1 - num2)
    zz2 = (den1 - den2)
    zz3 = (den1 - denX)

    if denX < den1 and denX > den2:     #Linear interpolation
        numX = num1 - ((zz1*zz3)/zz2)
    elif denX < den1 and denX < den2:   #Linear extrapolation (extrapolate to the left)
        numX = num1 - ((zz1*zz3)/zz2)
    elif denX > den1 and denX > den2:   #Linear extrapolation (extrapolate to the right)
        numX = num1 + ((zz1*(-zz3))/zz2)
    else:
        return None                     #This should never happen, but just in case

    return numX                         #(interpolated or extrapolated numerator)

def denomLinExtOrInterPol(num1: int, num2: int, numX: int, den1: int, den2: int):
    """Figure out if input needs linear interpolation or extrapolation, 
    then return the unknown numerator.
    
    Where:
    num1 = first numerator
    num2 = second numerator
    numX = denX's numerator  
    den1 = first denominator
    den2 = second denominator
    denX = denominator to be found
    """
    if num1 == num2 and num1 == numX and num2 == numX:
        raise ValueError("The denominators cannot be equal.")
    elif den1 == den2:
        raise ValueError("The denominators cannot be equal.")

    zz1 = (den1 - den2)    
    zz2 = (num1 - numX)
    zz3 = (num1 - num2)

    if denX < den1 and denX > den2:     #Linear interpolation
        numX = num1 - ((zz1*zz3)/zz2)
    elif denX < den1 and denX < den2:   #Linear extrapolation (extrapolate to the left)
        numX = num1 - ((zz1*zz3)/zz2)
    elif denX > den1 and denX > den2:   #Linear extrapolation (extrapolate to the right)
        numX = num1 + ((zz1*(-zz3))/zz2)
    else:
        return None                     #This should never happen, but just in case

    return numX                         #(interpolated or extrapolated numerator)

def estimateNextPeriodStart(stDate1, stDate2, stDate3):
    """ Run a rolling average of the last 3 period start dates
    OR Use linear extrapolation between Date 1 and Date 2, then Date 2 and Date 3, then average those two. 

    Actually now that I think of it, I can find the standard deviation, given more dates in the past, and use that to create a confidence score for the next date.
    """

    stJdDate1 = convertDatetoJD(stDate1)
    stJdDate2 = convertDatetoJD(stDate2)
    stJdDate3 = convertDatetoJD(stDate3)

    estNxtPerSt1 = numLinExtOrInterPol(stJdDate1,stJdDate2,4,5,7) #Estimate of next period start date in JD number
    estNxtPerSt2 = numLinExtOrInterPol(stJdDate1,stJdDate3,4,6,7) #Estimate of next period start date in JD number
    estNxtPerSt3 = numLinExtOrInterPol(stJdDate2,stJdDate3,5,6,7) #Estimate of next period start date in JD number

    #Write code the get standard deviation, average estimate of JD date and confidence score here
    avgStartDate = average([estNxtPerSt1, estNxtPerSt2, estNxtPerSt3])

    return avgStartDate

def covertJDToDate(JD):
    """Do the reverse of convertDatetoJD for terminal output"""

    #Use the inverse of the formula from convertDatetoJD to convert JD back to year, month and day.

    return None #(Return the date in the format of "YYYY-MM-DD")

def main():