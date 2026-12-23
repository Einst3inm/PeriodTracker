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

def sign(x):
    """Return 1, 0 or -1 for the sign of x (used by date2JD)."""
    return (x > 0) - (x < 0)


def date2JD(year: int, month: int, day: int, UT):
    """Convert "YYYY-MM-DD" to a Julian Date (JD) number.
    From my AeroSpace Experience, this is the easiest way I can think to turn a date into a manipulatable number.

    Where:
    year    = Year
    month   = Month
    day     = Day
    UT      = Universal Time, Hour decimal

    Valid for dates from 1801 to 2099, the range USNO gives for this formula.
    """

    J_0 = (367 * year
        - floor((7 * (year + floor((month + 9) / 12))) / 4)
        + floor((275 * month) / 9)
        + day + 1721013.5
        - 0.5 * sign(100 * year + month - 190002.5) + 0.5)   #Last USNO term: right for 1801-2099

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

    total   = round(UT * 3600)              #Round once, to whole seconds, so 60 seconds can't appear
    hours   = total // 3600
    minutes = (total % 3600) // 60
    seconds = total % 60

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

    Z = floor(JD + 0.5)                 #Day number at noon of the calendar day (days start at midnight UT)

    #Recover UT from the fractional part, rounded once to whole seconds
    hour, min, sec = UT2hhmmss((JD + 0.5 - Z) * 24)
    if hour == 24:                      #Rounding reached the next midnight
        Z, hour = Z + 1, 0

    L = Z + 68569
    N = floor(4 * L / 146097)
    L = L - floor((146097 * N + 3) / 4)
    I = floor(4000 * (L + 1) / 1461001)
    L = L - floor(1461 * I / 4) + 31
    J = floor(80 * L / 2447)
    K = L - floor(2447 * J / 80)        #Days
    L = floor(J / 11)
    J = J + 2 - 12 * L                  #Months
    I = 100 * (N - 49) + I + L          #Years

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

    if den1 == den2:
        raise ValueError("The two denominators must be different.")

    #One straight-line formula covers interpolation (denX between den1 and den2)
    #and extrapolation (denX outside them), whichever point comes first
    numX = num1 + (num2 - num1) * (denX - den1) / (den2 - den1)

    return numX                         #(interpolated or extrapolated numerator)

def denomLinExtOrInterPol(num1: int, num2: int, numX: int, den1: int, den2: int):
    """Figure out if input needs linear interpolation or extrapolation, 
    then return the unknown denominator.
    
    Where:
    num1 = first numerator
    num2 = second numerator
    numX = denX's numerator  
    den1 = first denominator
    den2 = second denominator
    denX = denominator to be found
    """

    if num1 == num2:
        raise ValueError("The two numerators must be different.")

    #Same straight line, solved for the denominator
    denX = den1 + (den2 - den1) * (numX - num1) / (num2 - num1)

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
    if N < 2:
        raise ValueError("Need at least 2 data points for sample standard deviation.")

    dtMean  = average(data)
    sumDiff = sum((x - dtMean)**2 for x in data)
    stDv    = (sumDiff/(N - 1))**0.5    #A sample standard deviation divides by N - 1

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

    total   = round(stDv * 86400)         #Round once, to whole seconds
    days    = total // 86400
    hours   = (total % 86400) // 3600
    minutes = (total % 3600) // 60
    seconds = total % 60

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