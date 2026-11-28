# data
https://file-examples.com/index.php/sample-video-files/
- earth_30s.mp4

https://changedetection.net/dataset2014/
- sofa




# Elevator FSM
floor_sensor = 1..4 | None

## input_manager:  // does latching, manages input state
input:
    hall_up_inputs, hall_down_inputs, cabin_inputs, floor_sensor
owned state:
    hall_up_requests, hall_down_requests, cabin_requests
output:
    hall_up_requests, hall_down_requests, cabin_requests

## scheduler:
input:
    hall_up_requests, hall_down_requests, cabin_requests
owned state:
    direction
output:
    target_floor


current_direction


floor = 1..4

direction = UP|DOWN|STOPPED

door = CLOSED|OPEN

