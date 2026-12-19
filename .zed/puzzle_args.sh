#!/bin/sh
# Turns the open file challenges/_<year>/_<day>/<file> into "-y <year> -d <day>",
# plus "-p <part>" for part_1.py and part_2.py. Prints nothing for any other file,
# so that aoc uses its defaults.
case "$1" in
  challenges/_*/_*/*) ;;
  *) exit 0 ;;
esac

year=$(echo "$1" | cut -d/ -f2 | tr -d _)
day=$(echo "$1" | cut -d/ -f3 | tr -d _)
printf -- '-y %s -d %s' "$year" "$day"

case "$(basename "$1")" in
  part_1.py) printf -- ' -p 1' ;;
  part_2.py) printf -- ' -p 2' ;;
esac
