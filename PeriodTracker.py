"""
Einstein Mwase
An Entry-Level Period Tracker
authored by an entry level python coder
"""

#I, the author of this Period Tracker, am a man writing code that should primarily be used by a woman. 
#I am venturing into a realm I have no personal experience with. 
#Nonetheless, I am going to teach myself how to traditionally track a period, then write code to automate this process. 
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
from math import floor 

def date2JD(year, month, day, UT):
    """Convert "YYYY-MM-DD" to a Julian Date (JD) number.
    From my AeroSpace Experience, this is the easiest way I can think to turn a date into a manipulatable number.

    Where:
    year    = Year
    month   = Month
    day     = Day
    UT      = Universal Time, Hour decimal
    """

    J_0 = (367 * year
        - floor((7 * (year + floor((month + 9) / 12))) / 4)
        + floor((275 * month) / 9)
        + day + 1721013.5)

    JD  = J_0 + (UT/24)

    return JD #(Return the JD number)

def UT2hhmmss(UT):
    """Convert Universal Time to hours, minutes, seconds format.

    Where:
    hours   = Hours
    minutes = Minutes
    seconds = Seconds
    UT      = Universal Time, Hour decimal
    """

    hours   = floor(UT)
    minutes = floor((UT - hours) * 60)
    seconds = round((UT - hours - (minutes/60)) * 3600)
    
    return hours, minutes, seconds

def jd2Date(JD):
    """Convert a Julian Date (JD) number to a "YYYY-MM-DD" format. 
    This function was built on top of: https://aa.usno.navy.mil/faq/JD_formula

    Where:
    hour    = Hours
    minutes = Minutes
    seconds = Seconds
    JD      = Julian Date/number
    UT      = Universal Time, Hour decimal
    """

    L = floor(JD) + 68569
    N = floor(4 * L / 146097)
    L = L - floor((146097 * N + 3) / 4)
    I = floor(4000 * (L + 1) / 1461001)
    L = L - floor(1461 * I / 4) + 31
    J = floor(80 * L / 2447)
    K = L - floor(2447 * J / 80)        #Days
    L = floor(J / 11)
    J = J + 2 - 12 * L                  #Months
    I = 100 * (N - 49) + I + L          #Years

    #Recover UT from fractional part of JD
    UT = (JD - floor(JD) - 0.5) * 24
    if UT < 0:
        UT += 24
    
    #Turn UT into hours, minutes, and seconds
    hour, min, sec = UT2hhmmss(UT)

    return I, J, K, hour, min, sec      #(Return YYYY-MM-DD hh:mm:ss)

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
    
    if numX < num1 and numX > num2:     #Linear interpolation
        denX = den1 - ((zz1*zz2)/zz3)
    elif numX < num1 and numX < num2:   #Linear extrapolation (extrapolate to the left)
        denX = den1 - ((zz1*zz2)/zz3)
    elif numX > num1 and numX > num2:   #Linear extrapolation (extrapolate to the right)
        denX = den1 + ((zz1*(-zz2))/zz3)
    else:
        return None                     #This should never happen, but just in case

    return denX                         #(interpolated or extrapolated denominator)

def estimateNextPeriodStart(stDate1, stDate2, stDate3):
    """ Run a rolling average of the last 3 period start dates
    OR Use linear extrapolation between Date 1 and Date 2, then Date 2 and Date 3, then average those two. 

    Actually now that I think of it, I can find the standard deviation, given more dates in the past, and use that to create a confidence score for the next date.
    """

    stJdDate1 = date2JD(stDate1)
    stJdDate2 = date2JD(stDate2)
    stJdDate3 = date2JD(stDate3)

    estNxtPerSt1 = numLinExtOrInterPol(stJdDate1,stJdDate2,4,5,7) #Estimate of next period start date in JD number
    estNxtPerSt2 = numLinExtOrInterPol(stJdDate1,stJdDate3,4,6,7) #Estimate of next period start date in JD number
    estNxtPerSt3 = numLinExtOrInterPol(stJdDate2,stJdDate3,5,6,7) #Estimate of next period start date in JD number

    #Write code the get standard deviation, average estimate of JD date and confidence score here
    avgStartDate = average([estNxtPerSt1, estNxtPerSt2, estNxtPerSt3])

    return avgStartDate

def main():
    '''Where all the fun happens'''

#zz1    = 2026-04-19 22:40:45               #Today's date
zz1UT   = 22 + (40/60) + (45/3600)
zz2     = date2JD(2026, 4, 19, zz1UT)
zz3     = jd2Date(zz2)

print("The Julian Date is", zz2, ".")   
print("The UT is", zz1UT, " hours.")   

(zd1, zd2, zd3, zd4) = zz3

print(" The reversed date is", zd1, "-", zd2, "-", zd3, "-", zd4, ".")

zz5 = floor(zz2)

print("the JD is", zz2, "and the floor JD is", zz5)

print(UT2hhmmss(zd4))
if __name__ == "__main__":
    main()