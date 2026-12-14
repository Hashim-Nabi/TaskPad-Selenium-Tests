# TaskPad Selenium tests (CSC418 Assignment 3) - FA23-BDS-057
21 headless-Chrome UI tests (pytest + Selenium, Python). Run in a container:
`docker build -t taskpad-tests . && docker run --rm --network taskpad_default -e BASE_URL=http://web -v $PWD/results:/results taskpad-tests`
