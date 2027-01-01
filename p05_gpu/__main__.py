import sys

from .report import debug_main, main

if "--debug" in sys.argv[1:]:
    debug_main()
else:
    main()
