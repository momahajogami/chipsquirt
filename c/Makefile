CC      = gcc
CFLAGS  = -Wall -Wextra -O2 -std=c99
LDFLAGS = -lm

demo: demo.o chipsquirt.o
	$(CC) $(LDFLAGS) -o $@ $^

demo.o: demo.c chipsquirt.h
	$(CC) $(CFLAGS) -c $<

chipsquirt.o: chipsquirt.c chipsquirt.h
	$(CC) $(CFLAGS) -c $<

clean:
	rm -f *.o demo demo.html

.PHONY: clean
