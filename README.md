# face_rectognition
Projekt rekrutacyjny do Koła Naukowego Robotyków który polega na stworzeniu aplikacji która rozpoznaje twarze, 
zaznacza na obrazie i podaje podstawowe informacje na ich temat. Możliwość rozbudowania do wersji z gazebo z 
symulacją robota zwracającego się w strone twarzy

## Wymagania (te które ja mialem u sb)
- Python 3.8+
- opencv-python>=4.8.0
- ROS2 jazzy
- gazebo harmonic

## Uruchomienie (u mnie dziala na ubuntu)
Po sklonowaniu 
aktywacja ros2
```bash
source /opt/ros/jazzy/setup.bash
# instalacje ew. zaleznosci
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

kompilacja projektu
```bash
colcon build --symlink-install
```

aktywacja srodowiska
```bash
source install/setup.bash
```

odpalanie projektu
```bash
ros2 launch face_sim sim.launch.py
```
powinien odpalic sie jednoczesnie widok z kamery i symulacja prostego elementu w gazebo imitujaca jakiegos robota


## Opis pakietow

- face_sim - zawiera swiat, prosty kij imitujacy robota i odpowiada za symulacje ogolnie na gazebo
- face_tracker - pakiet z glownym plikiem rozpoznajacy twarz, przeliczajacy skret i wysylajacy na jednym nodzie do gazebo (rotator/cmd_pos)
- w glownym katalogu jest jeszce main.py czyli pierwsza testowa wersja projektu gdzie sie uczylem i robilem jakies lsoowe rzeczy
