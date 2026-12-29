from voice import mk
END=28.5
# "Toyota Altis" + the second, correct "1.6G" take (the first take at 6.1-7.0 s is dropped)
V=[(0,9142,2.54,5.42),(3.31,9144,5.10,6.08),(4.55,9144,7.58,10.0),(13.97,9148,1.25,3.7),(17.0,9144,10.12,12.12),(19.0,9149,1.66,7.05)]
if __name__=='__main__':mk(V,END,'vo3.wav')
