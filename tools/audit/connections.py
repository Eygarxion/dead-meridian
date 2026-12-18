import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'structures'))
import reconnect

if __name__ == '__main__':
    sys.argv = [a for a in sys.argv if a != '--apply']
    reconnect.main()
