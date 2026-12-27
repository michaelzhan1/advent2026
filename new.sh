# checks
if [[ $# -ne 1 ]]; then
    echo "Usage: $0 <day>" >&2
    exit 1
fi

if  [[ ! "$1" =~ ^[0-9]+$ ]] || (( $1 < 1 || $1 > 12 )); then
    echo "Day must be between 1 and 12 (inclusive)" >&2
    exit 1
fi

padded=$(printf "%02d" "$1")

if [[ -d "$padded" ]]; then
    echo "Day $padded already exists" >&2
    exit 1
fi

# create

mkdir $padded
touch $padded/$padded.in
touch $padded/$padded.py

cat <<EOF > $padded/$padded.py
from utils import read_lines


def part1(lines):
    pass


def part2(lines):
    pass


def main():
    lines = read_lines(__file__, "$padded.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
EOF
