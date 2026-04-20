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

def date2JD(year: int, month: int, day: int, UT):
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

def stDev4JD(data):
    """Find the Standard Deviation of sample dates.

    Where:
    data    = list of numbers (JD dates or cycle lengths)
    N       = number of samples
    dtMean  = data mean
    sumDiff = sum of squared differences from the mean
    stDv    = sample standard deviation
    """

    N       = len(data)
    if N < 4:
        N = N - 1
    if N < 2:
        raise ValueError("Need at least 2 data points for sample standard deviation.")

    dtMean  = average(data)
    sumDiff = sum((x - dtMean)**2 for x in data)
    stDv    = (sumDiff/N)**0.5

    return stDv #Standard Deviation

def stDevJD2Time(stDv):
    """Convert a JD standard deviation (in days) to days, hours, minutes, seconds.

    Where:
    stDv    = standard deviation in days (decimal)
    days    = whole days
    hours   = remaining hours
    minutes = remaining minutes
    seconds = remaining seconds
    """

    days    = floor(stDv)
    hours   = floor((stDv - days) * 24)
    minutes = floor((stDv - days - hours/24) * 24 * 60)
    seconds = round((stDv - days - hours/24 - minutes/1440) * 86400)

    return days, hours, minutes, seconds

def main():
    '''Where all the fun happens'''

#zz1    = 2026-03-14 12:00:00               #Period Start Date 1
date1UT = 12 + (0/60) + (0/3600)            #Universal Time for PS Date 1
date1   = date2JD(2026, 3, 14, date1UT)     #Julian Date for PS Date 1

#zz2    = 2026-04-09 22:40:45               #Date 2
date2UT = 22 + (40/60) + (45/3600)          #Universal Time for PS Date 2
date2   = date2JD(2026, 4, 9, date2UT)      #Julian Date for PS Date 2

#zz3    = 2026-05-06 12:00:00               #Date 3 
date3UT = 12 + (0/60) + (0/3600)            #Universal Time for PS Date 3
date3   = date2JD(2026, 5, 6, date3UT)      #Julian Date for PS Date 3

estNPS1 = numLinExtOrInterPol(date1,date2,3,4,6) #Next PS date estimate in JD number
estNPS2 = numLinExtOrInterPol(date1,date3,3,5,6) #Next PS date estimate in JD number
estNPS3 = numLinExtOrInterPol(date2,date3,4,5,6) #Next PS date estimate in JD number

avgPSAv = average([estNPS1, estNPS2, estNPS3])

est1    = jd2Date(estNPS1)
(YY1, MM1, DD1, hh1, mm1, ss1) = est1
print(" The 1st Estimate PS date:", YY1, "-", MM1, "-", DD1, " ", hh1, ":", mm1, ":", ss1)

est2    = jd2Date(estNPS2)
(YY2, MM2, DD2, hh2, mm2, ss2) = est2
print(" The 2nd Estimate PS date:", YY2, "-", MM2, "-", DD2, " ", hh2, ":", mm2, ":", ss2)

est3    = jd2Date(estNPS3)
(YY3, MM3, DD3, hh3, mm3, ss3) = est3
print(" The 3rd Estimate PS date:", YY3, "-", MM3, "-", DD3, " ", hh3, ":", mm3, ":", ss3)

print(" ")
estAvg  = jd2Date(avgPSAv)
(YYA, MMA, DDA, hhA, mmA, ssA) = estAvg
stDev   = stDev4JD([estNPS1, estNPS2, estNPS3])
print("The standard deviation is:", stDev)
sDT     = stDevJD2Time(stDev)
print("Your next period is estimated to be on", YYA, "-", MMA, "-", DDA, " ", hhA, ":", mmA, ":", ssA)
print("Give or take ", sDT[0], " days,", sDT[1], " hours,", sDT[2], " minutes,", sDT[3], " seconds,")

if __name__ == "__main__":
    main()