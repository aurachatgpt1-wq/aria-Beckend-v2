

--- PAGE 1 ---
       
1/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
 
Viale Caproni 15/17 – 38068 – Rovereto – TN – ITALIA 
 +39 0464 455400    E-mail info@alitechbaking.com 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
HMI OPERATOR MANUAL 
 
BKR-G-L 4000x32 
 
 
- ACCORDING TO MACHINERY DIRECTIVE 2006/42 CE - 
 
. 
 
Original manual 
Version: Rev.0.1 
19/03/2025 


--- PAGE 2 ---
       
2/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
INDEX 
1 
WARNINGS AND GENERAL INFORMATION .......................................................... 4 
1.1 
INTRODUCTION ............................................................................................................................ 4 
2 
USERS KEY ........................................................................................................... 5 
3 
HOME Page ......................................................................................................... 7 
3.1 
KEY MANAGEMENT PAGE ......................................................................................................... 9 
3.1.1 
Modify Key ....................................................................................................................................... 9 
3.1.2 
Write new key ................................................................................................................................... 9 
3.2 
ELECTRICAL CONSUMPTION PAGE ....................................................................................... 10 
3.3 
LINE ALARM PAGE..................................................................................................................... 11 
4 
MACHINE PAGES ............................................................................................... 12 
4.1 
LOCAL COMMANDS HEADER ................................................................................................. 12 
4.2 
MACHINE POP UP MENU ........................................................................................................... 13 
4.3 
MOTORS ........................................................................................................................................ 14 
4.3.1 
Motor Pop Up ................................................................................................................................. 15 
4.3.1.1 
Main .......................................................................................................................................................... 15 
4.3.1.2 
Comandos Manuals .................................................................................................................................. 16 
4.4 
CARREGAMENTO FORNO GROUP .......................................................................................... 17 
4.4.1 
Enfornador ...................................................................................................................................... 17 
4.4.1.1 
Main Page ................................................................................................................................................. 17 
4.4.1.2 
Settings Page ............................................................................................................................................. 18 
4.4.1.3 
Info Page ................................................................................................................................................... 19 
4.4.1.4 
Machine Alarms Page ............................................................................................................................... 20 
4.5 
FORNO GROUP ............................................................................................................................ 21 
4.5.1 
Forno ............................................................................................................................................... 21 
4.5.1.1 
Main Page ................................................................................................................................................. 21 
4.5.2 
Entrada ............................................................................................................................................ 25 
4.5.2.1 
Main Page ................................................................................................................................................. 25 
4.5.3 
Saida ................................................................................................................................................ 26 
4.5.3.1 
Main Page ................................................................................................................................................. 26 
4.5.4 
Recipes Page ................................................................................................................................... 28 
4.5.4.1 
Create new recipe ..................................................................................................................................... 28 
4.5.4.2 
Select a recipe ........................................................................................................................................... 29 


--- PAGE 3 ---
       
3/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
4.5.4.3 
Save a recipe ............................................................................................................................................. 29 
4.5.4.4 
Activate a recipe ....................................................................................................................................... 29 
4.5.4.5 
Read a recipe ............................................................................................................................................ 29 
4.5.4.6 
Rename a recipe ....................................................................................................................................... 30 
4.5.4.7 
Delete a recipe .......................................................................................................................................... 30 
4.5.5 
Trend Page ...................................................................................................................................... 31 
4.5.6 
Alarms Page .................................................................................................................................... 32 
4.6 
DESCARREGAMENTO FORNO GROUP................................................................................... 33 
4.6.1 
Desenfornador ................................................................................................................................. 33 
4.6.1.1 
Main Page ................................................................................................................................................. 33 
4.6.1.2 
Settings Page ............................................................................................................................................. 35 
4.6.1.3 
Info Page ................................................................................................................................................... 36 
4.6.1.4 
Machine Alarms Page ............................................................................................................................... 37 
5 
PUSHBUTTONS .................................................................................................. 38 
5.1 
 ELECTRIC PANEL....................................................................................................................... 38 
5.2 
OPERATOR PANEL OP1 ............................................................................................................. 38 
5.3 
OVEN LOADER PL1..................................................................................................................... 39 
5.4 
OVEN UNLOADER PL2 ............................................................................................................... 40 
5.5 
OVEN LOADER DOOR ACCESS ................................................................................................ 41 
6 
LINE ALARMS .................................................................................................... 42 
6.1 
GENERAL ...................................................................................................................................... 42 
6.2 
OVEN LOADER ............................................................................................................................ 50 
6.3 
OVEN ............................................................................................................................................. 61 
6.4 
OVEN UNLOADER ...................................................................................................................... 81 
6.5 
MOTORS ........................................................................................................................................ 87 
7 
NOTE ................................................................................................................. 89 
 


--- PAGE 4 ---
       
4/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
1 WARNINGS AND GENERAL INFORMATION 
 
1.1 INTRODUCTION 
This manual is the property of Alitech SRL, the contents of this document may not be copied or transferred to the third 
parties. All rights reserved. Before operating the system, please read this document carefully. 
The purpose of this manual is to provide instructions for HMI (Human Machine Interface) usage by line operators. 
 
 
 
 
 
 
 


--- PAGE 5 ---
       
5/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
2 USERS KEY 
 
Access to some screens, as well as the activation of certain functions or the editing of certain fields, is only possible by 
inserting the correct EUCHNER physical key into the appropriate reader located on the main panel door or on the 
operator panel pulpit. 
 
A gray background on a button or field indicates that the object is not activatable with the access level associated with 
the entered key. Below are some examples of activatable objects and how they look when they are not. 
 
 
 
 
 
 
 
The levels that can be associated with the keys are shown below with a list of the operations allowed. A higher level 
user can always operate as a lower level user in addition to having further consents. 
 
• Operator 
• 
navigate between the various pages of the panel except for the one dedicated to machine settings and user 
management; 
• 
select and activate/stop automatic/manual mode for each machine; 
• 
silence and reset machine alarms; 
• 
select and activate recipes; 
• 
modify recipe parameters. 
 
• Advance Operator 
Activateable objects 
NON-activatable objects 


--- PAGE 6 ---
       
6/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• 
turn off/on the oven burners during production; 
• 
activate StandBy mode for the oven burners. 
 
• Supervisor 
• 
write user keys by accessing the corresponding page; 
• 
select, activate, save, rename and delete recipes; 
• 
reset machine automation steps. 
 
• Maintenance 
• 
access the motors manual commands; 
• 
access the pages dedicated to machine settings; 
• 
activate machine maintenance functions (e.g. oven chains lubrication cycle). 
 


--- PAGE 7 ---
       
7/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
3 HOME Page 
The HOME page is the screen displayed when the HMI panel starts up. 
 
 
1) Machine group selection: buttons to access the screens dedicated to the management of the machines belonging to 
the various groups. When pressed, the main page of the first machine belonging to the selected group will be 
displayed. 
 
2) Menu Tab: by acting on the bar in the figure, the pop up containing the navigation buttons shown in the following 
figure will be displayed 
3 
4 
5 
2 
1 


--- PAGE 8 ---
       
8/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
 
3) Machine Status: current operating status of the machine. The possible states are: 
• 
OFF → No active cycle, machine stopped. 
• 
Modo Auto (blinking) → Automatic cycle ready to be activated, no alarms present. 
• 
Marcha Auto → Automatic cycle active, motors running. 
• 
Modo Manual (blinking) → Manual cycle ready to be activated, no alarms present. 
• 
Marcha Manual → Manual cycle active, possibility to enable manual motor operation. 
 
4) Machine Alarm: indicator showing the presence of at least one active alarm for the corresponding machine. 
 
5) Language Change: button to switch texts between English and Portuguese and vice versa. 
Return to main screen 
User Key Management Page Access (chapter 3.1) 
Access to the electrical panel consumption monitoring page. (chapter 3.2) 
Access page to view active alarms line (capitolo 3.3) 
Runtime shutdown 


--- PAGE 9 ---
       
9/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
3.1 KEY MANAGEMENT PAGE 
This page is displayed by pressing the corresponding button in the “Pop Up Menu” of the “HOME” screen (chapter 3) 
and allows the management of user keys. These screens can only be accessed by inserting a key with an access level of 
“Supervisor” or higher. 
 
 
 
3.1.1 Modify Key 
1) Insert a key with the appropriate access level to enter the above screen; 
2) enter the new values for access level (which cannot be higher than the current one), username, group name and 
department in the “Escreva” fields; 
3) press the “Escreva chave” button and wait for the writing to take place, referring to the indicator lights on the right 
side of the screen; 
4) remove the key from the reader 
 
Once writing has taken place, it is always possible to check the values associated with the key through the “Atual” 
fields. 
 
3.1.2 Write new key 
1) Enter a key with the appropriate access level to access the above screen; 
2) remove the key used to access the screen and insert the new key to be written within 5 seconds. Failure to insert the 
new key within 5 seconds will not allow any subsequent writing. 


--- PAGE 10 ---
       
10/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
3) enter the values for access level (which cannot be higher than that of the key used to access the page), username, 
group name and department in the “Escreva” fields; 
4) press the “Escreva chave” button and wait for the writing to take place, referring to the indicator lights on the right 
side of the screen; 
5) remove the key from the reader; 
6) If you want to write another key, re-insert the key with the appropriate level used for the first writing and follow the 
steps from point 2. 
 
Once writing has taken place, it is always possible to check the values associated with the key through the “Atual” 
fields. 
 
 
3.2 ELECTRICAL CONSUMPTION PAGE 
This page is displayed by pressing the corresponding button in the “Pop Up Menu” of the “HOME” screen (chapter 3). 
 
The current values of single-phase and three-phase voltage, line currents, active power consumption, and frequency are 
displayed. Additionally, a history of the maximum recorded values for each parameter is available.


--- PAGE 11 ---
       
11/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
3.3 LINE ALARM PAGE 
This page is displayed by pressing the corresponding button in the “Pop Up Menu” of the “HOME” screen (chapter 3). 
 
 
The general alarms and those corresponding to the various machines in the line that are currently active are displayed. 
Through the button 
 it is possible to access the alarm history. 
Pressing the button 
 allows the reset of alarms that are still active when the conditions that generated the display of 
these alerts no longer exist. 


--- PAGE 12 ---
       
12/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4 MACHINE PAGES 
4.1 LOCAL COMMANDS HEADER 
At the top of the screen for each machine in any group, the local command bar appears. 
 
 
1) Automatic cycle: automatic cycle selection for the displayed machine 
 
2) Manual cycle: manual cycle selection for the displayed machine 
 
3) Start:keep this button pressed until the acoustic signal stops to activate the cycle selected via selector buttons 1 or 2 
for the displayed machine. The cycle can only be activated with selector buttons 1 or 2 flashing and the activation of 
the cycle is confirmed by the permanent colouring of these. 
 
4) Stop: press this button to stop the cycle currently active for the displayed machine. Deactivation is indicated by the 
flashing of selector buttons 1 or 2. 
 
IMPORTANT:in case of an active automatic cycle for the machines in the “Forno” group, press and hold the stop 
button for 2 seconds to initiate the shutdown phase, followed by the deactivation of the automatic cycle. 
 
5) Machine Status: name of the displayed machine, with its color changing according to the current state. Using the 
"Enfornador" machine as an example, the possible states are: 
• 
 → No active cycle, machine stopped. 
3 
4 
1 
2 
5 
Automatic Cycle OFF 
(blinking) Automatic cycle ready 
to be activated 
Automatic Cycle Active 
Manual Cycle OFF 
(blinking) Manual Cycle Ready 
to be activated 
Manual Cycle Active 


--- PAGE 13 ---
       
13/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• 
 → (blinking) Automatic cycle ready to be activated. 
• 
 → Automatic cycle active, motors running. 
• 
 → (blinking) Manual cycle ready to be activated. 
• 
 → Manual cycle active, possibility to enable manual motor operation. 
• 
 → Machine in critical fault, total stop. The automatic or manual cycle cannot be activated 
as long as the fault persists. 
• 
 → Machine in non-critical fault. Presence of alarms with neither automatic nor manual 
cycle active or selected. 
 
4.2 MACHINE POP UP MENU 
 By clicking on the tab located at the bottom of the screen for each machine in any group, the pop-up shown in the 
figure is displayed. 
 
 
 
 
1) Navigation Buttons: These buttons allow access to the various subpages related to the selected machine. 
2 
1 
3 


--- PAGE 14 ---
       
14/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
 
2) Machine buttons: using these buttons you can access the main screen of the various machines in the group 
 
3) Home: return to HOME screen (chapter 3) 
 
 
4.3 MOTORS 
On the main screen of each individual machine, the motors that make up the machine are displayed. Below are the states 
that the various motors can assume based on their current operation: 
Motor stopped, no movement or active cycle; ready and waiting for 
automatic or manual cycle activation. 
Automatic cycle active, motor waiting for start or torque command. 
Running or torque active in automatic mode. 
Manual cycle active, motor waiting for start command. 
Manual mode running active. 
Access to the sub-page dedicated to 
recipe management from which it 
will be possible to select, create, 
modify and activate a recipe 
Access to the sub-page dedicated to 
machine settings from which it will be 
possible to view and modify operating 
parameters 
Access to the sub-page dedicated to 
viewing machine operating information 
Access to the sub-page dedicated 
to viewing the currently active 
machine alarms and the alarm 
history 
Access to the subpage dedicated to 
machine maintenance 


--- PAGE 15 ---
       
15/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
 
 
 
4.3.1 Motor Pop Up 
4.3.1.1 Main 
The pop-up shown in the figure is opened, initially displaying the Main screen, by pressing one of the motors displayed 
on the main page of each machine. From this screen, it is possible to monitor the operating parameters and the current 
operating status of the selected motor. 
 
The number and type of parameters displayed vary depending on the selected motor. 
Motor disconnected, automatic and manual cycles deactivated. 
Motor in fault, automatic and manual cycle deactivated. 


--- PAGE 16 ---
       
16/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4.3.1.2 Comandos Manuals 
Once the manual cycle for the displayed machine (and corresponding motors) is selected and activated using the 
dedicated local controls (chapter 4.1), it is possible to control the operation of individual motors without logic by 
accessing the dedicated screen. This can be done by clicking "Comandos Manuales" from the Main window of the 
Motor Pop-Up (chapter 4.3.1.1). 
 
 
1) Manual Commands: set a speed and use the start buttons to manually control the motor. Depending on the selected 
motor, it may or may not be possible to activate rotation in both directions. 
2) Reference Request: when a servo-type motor is selected, the corresponding button will be displayed. This button 
allows the activation of the automatic procedure to search for the zero sensor and reset the motor encoder. Below 
are the steps for encoder reset: 
1) Activate the manual cycle for the motor. 
2) Press the reference request button. 
3) The blinking of the button indicates that the procedure has been activated. 
4) The motor will automatically run until the zero sensor is reached. 
5) The encoder value will then be reset to match the sensor position. 
6) The button will stop blinking, signaling the end of the procedure. 
The procedure can be terminated at any time before completion by pressing the button again or deactivating the 
manual cycle. 
.
1 
2 


--- PAGE 17 ---
       
17/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4.4 CARREGAMENTO FORNO GROUP 
4.4.1 Enfornador 
4.4.1.1 Main Page 
This page is displayed by clicking the “Carregamento Forno” group button on the "HOME" screen (chapter 3). 
 
 
1) Machine local commands: selection and activation of automatic/manual cycle for the “Enfornador” machine. Refer 
to the chapter 4.1. 
 
2) Machine motor buttons: display current operating status of motors. Refer to chapter 4.3. 
 
3) Automation Step: current operational cycle status of the various sub-machines. In case of abnormal behavior from 
the machine, the "Reset" button can be used to activate the procedure to return the corresponding sub-machine to the 
starting cycle position. 
 
4) Mode Selection: Selector used to determine the source for selecting the automatic/manual cycle. 
• P/B → cycle selection via the selector mounted on the physical control panel PL1 (chapter 5.3) on the oven 
loader. In this case, the local commands buttons at point 1 will no longer be active. 
• HMI → cycle selection via local commands buttons at point 1. The selector mounted on the physical control 
panel PL1 (chapter 5.3) on the oven loader will no longer be active in this case. 
 
3 
4 
5 
6 
2 
1 


--- PAGE 18 ---
       
18/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
5) Force Peelboard Transfer: if this mode is activated (selector in the ON position), the picking belt reaches the upper 
position to allow the peelboards to pass from the infeed roller conveyor to the outfeed roller conveyor without 
starting the pick-up cycle. Activate this mode only in the absence of product on the peelboards. This mode must be 
deactivated manually, as the presence of the product is not automatically detected. 
 
6) Intermediate Conveyor Flip Mode: read-only information regarding the operating mode selected by the recipe for 
the intermediate conveyor belt loading the oven. If ON, the belt's nosebar will be in the raised position to allow the 
product to be flipped during the oven loading process. 
 
4.4.1.2 Settings Page 
This page is displayed by clicking on the button 
 present by opening the “Machine Pop Up Menu” (chapter 4.2). 
 
 
Page dedicated to viewing and modifying the operating parameters (positions and speeds) of the various components of 
the machine. 
 
WARNING: Entering incorrect values may impair the correct functioning of the machine. 


--- PAGE 19 ---
       
19/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
  
4.4.1.3 Info Page 
This page is displayed by clicking on the button 
 present by opening the “Machine Pop Up Menu” (chapter 4.2). 
 
Page dedicated to displaying information regarding the status of exchange signals with the upstream and downstream 
conveyors of the oven loading system. 


--- PAGE 20 ---
       
20/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4.4.1.4 
Machine Alarms Page 
This page is displayed by clicking on the button 
 present by opening the “Machine Pop Up Menu” (chapter 4.2). 
 
 
The currently active general and specific alarms for the selected machine are displayed. 
Through the button 
 it is possible to access the alarm history of the selected machine. 
Pressing the button 
 allows the reset of alarms that are still active when the conditions that generated the display of 
these alerts no longer exist 


--- PAGE 21 ---
       
21/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4.5 FORNO GROUP 
4.5.1 Forno 
4.5.1.1 Main Page 
 This page is displayed by clicking the “Forno” group button on the "HOME" screen (chapter 3). 
 
 
1) Machine local commands: selection and activation of automatic/manual cycle for the “Forno” machine. Refer to 
the chapter 4.1. 
 
2) Machine motor buttons: display current operating status of motors. Refer to chapter 4.3 
 
3) Burner info 
- Status: current operating state of the burner. The possible states in which the burner can be found are: 
• 
Off: burner flame off 
• 
Purging: the burner enters this state every time it receives a request for ignition from off. During this phase 
the flame is off, the combustion air damper is fully open and its fan is running. The burner's washing cycle 
lasts approximately 10 minutes, after which the burner goes into the "Flame On" state. 
• 
Flame On: burner flame enabled and self-regulated to reach the temperature setpoint set for the combustion 
chamber. 
1 
2 
3 
4 
6 
7 
2 
2 
5 


--- PAGE 22 ---
       
22/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• 
Reduction: temperature SetPoint for the combustion chamber is automatically reduced following 
overtemperature conditions in the corresponding cooking zones or following the activation of the 
“StandBy” mode. 
• 
Fault: burner in alarm. Refer to the burner manual for the cause of the fault and for the reset procedure. 
• 
Disabled: burner switched off manually via HMI command. 
- 
Combustion Temp.: current temperature value inside the combustion chamber 
- 
SP Combustion: temperature value to be reached in the combustion chamber. It coincides with the value set by 
the recipe unless the burner is in the “Reduction” state. In this last case the value is replaced by the standby 
SetPoint set by the recipe or by the automatically recalculated value (value from the recipe minus 20%) in the 
case of corresponding cooking chamber overtemperatures 
- 
Flame Power: current value of the burner flame power automatically adjusted to reach and maintain the SetPoint 
temperature value for the combustion chamber 
- 
Burner Management: by pressing this button you can switch from one state to another among those listed:   
• Enabled: burner flame switching on and off automatically managed based on the current working status 
of the oven 
• Disabled:forced manual shutdown of the burner flame, subsequent ignition request commands will be 
ignored 
- 
Return Temp.: current temperature value inside the combustion gas recirculation return channel 
- 
Exhaust Temp.: current temperature value of the flue gas exiting the combustion chamber extraction 
chimney. 
4) Dampers: Current opening percentage values of the motorized dampers. The value "0%" corresponds to a 
completely closed damper, while "100%" corresponds to a fully open damper. By interacting with the damper field, 
the pop-up shown in the figure will be displayed, from which the operating status of each damper can be 
determined. 
 
The possible states are: 
- 
Oven Off: oven not in automatic mode, damper completely closed (0%) 
- 
Heating: oven in automatic mode and in heating phase, damper completely closed (0%) 


--- PAGE 23 ---
       
23/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
- 
Recipe: oven in automatic operation and in production, damper opening value set by recipe 
- 
Gap Control: overtemperature detected in the relevant cooking chamber. Top/bottom/preheating damper 
completely closed (0%) while steam damper completely open (100%) 
- 
Cooling: oven in shutdown phase. Top/bottom/preheating damper at the opening value set by recipe while steam 
damper fully open (100%) 
 
Selected and activated the manual cycle for the “Forno” machine via the dedicated local commands (chapter 4.1), it 
is possible to control the opening of individual dampers without logic by activating the dedicated screen by clicking 
“Comandos Manuals” starting from the pop-up window in the previous figure 
 
5) Burner: by clicking on the icon showing the burner, the pop up in the figure will be displayed 
 
1) Burner Info: information regarding the operation and current status of the burner. Refer to the point 3 chapter 
4.5.1.1 
2) Disable: pressing (flashing button) will force the flame to be manually turned off; subsequent ignition request 
commands will be ignored. Press again (no flashing) to enable automatic ignition and extinguishing of the 
flame, managed based on the current working status of the oven 
1 
2 
3 


--- PAGE 24 ---
       
24/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
3) StanBy: pressing (flashing button) activates the standby mode for the selected burner. The flame power of the 
burner will be self-regulated to reach the temperature in the combustion chamber set in the recipe for this mode. 
Press again (no flashing) to activate the normal operation of the burner. 
Activate this mode following long production gaps to avoid reaching excessive temperatures inside the cooking 
chambers when the oven is empty. 
 
Selected and activated the manual cycle for the Forno machine via the dedicated local commands (chapter 4.1), it is 
possible to control the burner fan without logic by activating the dedicated screen by clicking “Comandos Manuals” 
from the pop-up window in the previous figure. 
 
6) Temperature Zone: current temperature value inside the cooking chamber. 
Memo SP represents the desired temperature value that you want to reach inside the cooking chamber for the active 
recipe. 
IMPORTANT: the Memo SP temperature value must then be reached by correctly adjusting the temperature 
SetPoint for the combustion chambers and the opening values of the various dampers. 
 
7) Oven Status: box containing the current operating status of the oven. The possible states are: 
 →automatic oven run not active, motors stopped and burners off. 
 
→automatic oven run activated (chapter 4.1), motors running and burners enabled. 
Desired temperatures reaching in the cooking chambers. 
 
  → desired temperatures in the baking chambers reached. Oven ready for 
production. 
 


--- PAGE 25 ---
       
25/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
  → shutdown phase activated (chapter 4.1), motors running with burners off. 
Waiting for shutdown temperatures to be reached in the baking chambers for transition to the OFF state. 
 
→ temperature in one or more baking chambers above the desired value 
 
 
4.5.2 Entrada 
4.5.2.1 Main Page 
This page is displayed by pressing the “Entrada” machine button, opening the “Machine Pop Up Menu” starting from a 
machine of the same group (chapter 4.2). 
 
1) Machine local commands: selection and activation of automatic/manual cycle for the “Forno” machine. Refer to 
the chapter 4.1 
 
2) Machine motor buttons: display current operating status of motors. Refer to chapter 4.3. 
 
3) Oven Status: box containing the current operating status of the oven. Refer to the point 7 chapter 4.5.1.1 
 
4) Chain lubrication: set the oven chain revolutions to be lubricated and activate the cycle using the selector. The 
cycle can be interrupted at any time by clicking on the selector again or wait for the set revolutions to be completed. 
At the automatic end of the cycle, an alarm with an audible warning is generated (F02131) signalling the need to lift 
the lubrication wheels resting on the chains. 
2 
1 
3 
4 
5 
6 


--- PAGE 26 ---
       
26/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
IMPORTANT: the lubrication cycle can only be enabled with the automatic cycle active for the Forno machine. 
 
IMPORTANT: bring both lubrication wheels to rest on the oven chains before activating the cycle. 
 
5) Chains Tensioning: display current tension pressure for the oven chains. 
 
6) Stones Temperature: display current stone temperature. 
 
 
4.5.3 Saida 
4.5.3.1 Main Page 
This page is displayed by clicking on the “Saida” machine button by opening the “Machine Pop Up Menu” starting 
from a machine of the same group (chapter 4.2). 
 
 
1) Machine local commands: selection and activation of automatic/manual cycle for the “Forno” machine. Refer to 
the chapter 4.1 
 
2) Machine motor buttons: display current operating status of motors. Refer to chapter 4.3. 
 
3) Oven Status: box containing the current operating status of the oven. Refer to the point 7 chapter 4.5.1.1. 
1 
3 
2 
4 


--- PAGE 27 ---
       
27/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4) Cleaning Brush: set height and speed for the stone cleaning brush 
 
IMPORTANT: Increase the height as the bristles of the brush wear out. Raise little by little, the brush should not be 
too pressed on the stones. Always check the physical position while changing the height. 
 


--- PAGE 28 ---
       
28/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4.5.4 Recipes Page  
This page is displayed by clicking on the button 
 present by opening the “Machine Pop Up Menu” of any machine 
in the group (chapter 4.2). 
 
Page dedicated to recipe management, from here it will be possible to create new recipes, modify existing ones and 
upload them to production. 
 
IMPORTANT: once a recipe has been selected or created, as explained in the following chapters, modifying its elements 
has no effect on the production parameters until the selected recipe is activated as explained in the chapter 4.5.4.4. 
 
4.5.4.1 Create new recipe 
1) Press the button 
 
2) Using the pop-up window that appears, enter the name for the new recipe and the number (optional) in the dedicated 
fields. Press OK. 
3) Assign values to the various recipe parameters, possibly reading the currently active recipe as a starting point 
(chapter 4.5.4.5). 
4) Save changes (chapter 4.5.4.3). 
5) If necessary, load the recipe to production (chapter 4.5.4.4). 
 


--- PAGE 29 ---
       
29/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
4.5.4.2 Select a recipe 
1) Via the drop-down menu 
 select the desired recipe you previously created from the list. 
2) If necessary, change the recipe parameter values possibly going to read the currently active recipe as a starting point 
(chapter 4.5.4.5). 
3) If you make changes, you can save them. (chapter 4.5.4.3). 
4) It is now possible to load the recipe into production (chapter 4.5.4.4), rename the recipe (chapter 4.5.4.6) or delete it 
(chapter 4.5.4.7). 
 
IMPORTANT: Once a recipe is selected, if changes are made to the parameters but these are not saved, the changes will 
be lost the next time the recipe is reopened. 
 
4.5.4.3 Save a recipe 
1) Create (chapter 4.5.4.1) or select a recipe (chapter 4.5.4.2). 
2) If necessary, change the recipe parameter values possibly going to read the currently active recipe as a starting point 
(chapter 4.5.4.5). 
3) Press the button 
 to save the changes. 
 
IMPORTANT: By clicking on the “Save” button, the parameters of the selected recipe are overwritten with the new 
modified values. This is therefore not a “Save As”. 
 
4.5.4.4 Activate a recipe 
1) Create (chapter 4.5.4.1) or select a recipe (chapter 4.5.4.2). 
2) If necessary, change the recipe parameter values possibly going to read the currently active recipe as a starting point 
(chapter 4.5.4.5). 
3) If you make changes, you can save them. (chapter 4.5.4.3). 
4) Activate the recipe via the button 
 to copy the value of the recipe elements into the production parameters. 
 
4.5.4.5 Read a recipe 
1) Create (chapter 4.5.4.1) or select a recipe (chapter 4.5.4.2). 
2) Via the button 
 it is possible to import the value of the current production parameters into the recipe 
elements so as to have a basis for changes. 
3) Save changes (chapter 4.5.4.3). 
4) You can now load the modified recipe into production (chapter 4.5.4.4). 
 


--- PAGE 30 ---
       
30/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
4.5.4.6 Rename a recipe 
1) Select a recipe (chapter 4.5.4.2). 
2) Press the button 
 displaying the pop up window where you can enter the new one for the recipe. 
3) Confirm by pressing OK. 
 
4.5.4.7 Delete a recipe 
1) Select a recipe (chapter 4.5.4.2). 
2) Press the button 
 to permanently delete the recipe. 
 
IMPORTANT: by pressing the button in question, no confirmation window will appear; when pressed the recipe will be 
deleted immediately. 
 


--- PAGE 31 ---
       
31/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4.5.5 Trend Page 
This page is displayed by clicking on the button 
 present by opening the “Machine Pop Up Menu” of any machine 
in the group (chapter 4.2). 
 
 
Page dedicated to viewing the time trend of the quantities involved in the PID control of the burners. 
Press the button highlighted in the figure to view the trend of the next burner. 
 
 


--- PAGE 32 ---
       
32/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4.5.6 Alarms Page 
This page is displayed by clicking on the button 
 present by opening the “Machine Pop Up Menu” of any machine 
in the group (chapter 4.2). 
 
 
The currently active general and specific alarms for the selected machine are displayed. 
Through the button 
 it is possible to access the alarm history of the selected machine. 
Pressing the button 
 allows the reset of alarms that are still active when the conditions that generated the display of 
these alerts no longer exist. 
 


--- PAGE 33 ---
       
33/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4.6 DESCARREGAMENTO FORNO GROUP 
4.6.1 Desenfornador 
4.6.1.1 Main Page 
 This page is displayed by pressing the “Descarregamento Forno” group button on the “HOME” screen (chapter 3) 
 
1) Machine local commands: selection and activation of automatic/manual cycle for the “Desenfornador” machine. 
Refer to the chapter 4.1 
 
2) Machine motor buttons: display current operating status of motors. Refer to chapter 4.3. 
 
3) Automation Step: current operational cycle status of the various sub-machines. In case of abnormal behavior from 
the machine, the "Reset" button can be used to activate the procedure to return the corresponding sub-machine to the 
starting cycle position. 
 
4) Mode Selection: Selector used to determine the source for selecting the automatic/manual cycle. 
• P/B → cycle selection via the selector mounted on the physical control panel PL2 (chapter 5.4) on the oven 
unloader. In this case, the local commands buttons at point 1 will no longer be active. 
• HMI → cycle selection via local commands buttons at point 1. The selector mounted on the physical control 
panel PL2 (chapter 5.4) on the oven unloader will no longer be active in this case. 
 
1 
2 
3 
4 
5 
6 
7 
8 


--- PAGE 34 ---
       
34/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
5) Reciprocator start position: read-only information regarding the starting position of the stroke set in the recipe. The 
arrangement of the product on the receiving belt varies based on this position. 
 
6) Reciprocator end position: read-only information regarding the end-of-stroke position set in the recipe. The 
arrangement of the product on the receiving belt varies based on this position. 
 
7) Receiving conveyor stop: read-only information regarding the working mode selected by recipe for the product 
receiving belt. If SIM, the belt movement is stopped during the deposit by the reciprocator. 
 
8) Forced product discharge: 
ON: the reciprocator reaches the product reject position on the chute. No stroke is performed. 
OFF: normal duty cycle for the reciprocator. 
 
 


--- PAGE 35 ---
       
35/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4.6.1.2  Settings Page 
This page is displayed by clicking on the button 
 present by opening the “Machine Pop Up Menu” (chapter 4.2). 
 
Page dedicated to viewing and modifying the working parameters (positions and speeds) of the various parts that make 
up the machine. 
 
ATTENTION: entering incorrect values may affect the correct functioning of the machine.  


--- PAGE 36 ---
       
36/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
  
4.6.1.3 Info Page 
This page is displayed by clicking on the button 
 present by opening the “Machine Pop Up Menu” (chapter 4.2). 
 
Page dedicated to displaying information regarding the status of the exchange signals with the conveyor downstream of 
the oven unloading. 


--- PAGE 37 ---
       
37/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
4.6.1.4 
Machine Alarms Page 
This page is displayed by acting on the button 
 present by opening the “Machine Pop Up Menu” (chapter 4.2). 
 
The currently active general and specific alarms for the selected machine are displayed. 
Through the button 
 it is possible to access the alarm history of the selected machine. 
Pressing the button 
 allows the reset of alarms that are still active when the conditions that generated the display of 
these alerts no longer exist. 
 


--- PAGE 38 ---
       
38/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
5 PUSHBUTTONS 
5.1  ELECTRIC PANEL 
 
5.2 OPERATOR PANEL OP1 
 
 
 
 
 
 
 
Riconoscimento allarmi linea attualmente attivi e conseguente 
tacitazione segnale acustico torrini luminosi. Le segnalazioni attive 
non verranno resettate.  
Reset allarmi linea per i quali non sussistono più le condizioni che 
li hanno generati.  
Il lampeggio del pulsante indica la presenza di allarmi attivi. 
Acknowledgement of currently active line alarms and consequent 
silencing of the acoustic signal of the light towers. Active signals 
will not be reset. 
Reset line alarms for which the conditions that generated them no 
longer exist. 
The flashing of the button indicates the presence of active alarms. 
Keep this button pressed until the acoustic signal stops to activate 
only the automatic cycle for all the machines in the line for which 
it has been selected via the HMI selectors (chapter 4.1) or physical 
ones on button panels. 
The flashing of the button indicates that the automatic cycle is not 
active for one or more machines for which it has been selected. 
Press this button to stop the currently active cycle, whether 
automatic or manual, for all machines in the line. 
 
IMPORTANT: in case of an active automatic cycle for the 
machines in the “Forno” group, hold down the stop button for 2 
seconds to start the shutdown phase with subsequent deactivation 
of the automatic cycle. 


--- PAGE 39 ---
       
39/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
 
 
 
5.3 OVEN LOADER PL1 
 
 
 
 
 
 
 
 
Reset line alarms for which the conditions that generated them no 
longer exist. 
The flashing of the button indicates the presence of active alarms. 
Acknowledgement of currently active line alarms and consequent 
silencing of the acoustic signal of the light towers. Active signals 
will not be reset. 
START: keep the selector in this position, until the acoustic signal 
is silenced, to activate the cycle selected for the “Enfornador” 
machine via the pushbutton selector or HMI selectors (chapter 
4.1). 
 
RESET: keep the selector in this position to reset the “Enfornador” 
machine alarms for which the conditions that generated them no 
longer exist. 
“Enfornador” machine cycle selection. The cycle must then be 
activated via a start command from the HMI (chapter 4.1) or from 
button panels. 
 
IMPORTANT: The selector is enabled or not depending on the 
source chosen for the cycle selection from the Main page of the 
“Enfornador” machine (point 4 chapter 4.4.1.1). 


--- PAGE 40 ---
       
40/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
 
 
5.4 OVEN UNLOADER PL2 
 
 
 
 
 
 
 
 
 
 
 
 
 
START: keep the selector in this position, until the acoustic signal 
is silenced, to activate the cycle selected for the “Desenfornador” 
machine via the pushbutton selector or HMI selectors (chapter 
4.1). 
 
RESET: keep the selector in this position to reset the 
“Desenfornador” machine alarms for which the conditions that 
generated them no longer exist. 
“Desenfornador” machine cycle selection. The cycle must then be 
activated via a start command from the HMI (chapter 4.1) or from 
button panels. 
 
IMPORTANT: The selector is enabled or not depending on the 
source chosen for the cycle selection from the Main page of the 
“Desenfornador” machine (punto 4 capitolo 4.6.1.1). 
Manual 
controls 
for 
moving 
the 
reciprocator 
of 
the 
“Desenfornador” machine. 
 
IMPORTANT: commands enabled only if the manual cycle is 
active for the machine. 
Manual controls for moving the loading shovel of the 
“Enfornador” machine. 
 
IMPORTANT: commands enabled only if the manual cycle is 
active for the machine. 


--- PAGE 41 ---
       
41/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
5.5 OVEN LOADER DOOR ACCESS 
 
Follow these steps to unlock access to the gate: 
1) Press the “Access Request ” button 1. 
2) The flashing of the button indicates that the access request has been sent to the machine. 
3) Wait for the cycle to end for any movements in progress at the time of the request. 
4) The “Access Request” button 1 will stop flashing and turn on permanently, indicating that access has been unlocked 
once all movement has been stopped. 
5) Open the door now. 
IMPORTANT: Opening causes the machine to stop in an emergency. 
6) Once the gate is closed, reset the access block using the “Access Reset” button 2. The buttons turning off indicates 
that the block has occurred. 
7) Reset emergency alarms via HMI or physical Reset buttons on pushbutton. 
8) Reactivate the machine cycle via HMI Start buttons or physical buttons on pushbutton 
 
IMPORTANT: if the gate does not open when access is unlocked, simply reset the lock using the “Access Reset” button 
2 to reactivate the machine cycle. 
 
1. Access Request 
2. Access Reset 


--- PAGE 42 ---
       
42/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
6 LINE ALARMS 
6.1 GENERAL 
F001-520SBE1 Botão de Paragem de Emergência do Painel Principal Pressionado 
Cause: Main electrical panel e-stop pressed. 
 
Reaction:  
• Automatic and manual operation of the Enfornador and Desenfornador motors is inhibited. 
• Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and chimney 
fans). 
• Burners shut off. 
  
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F002-872SBE1 HMI Panel E-Stop Button Pressed 
Cause: HMI panel e-stop pressed. 
 
Reaction:  
• Automatic and manual operation of the Enfornador and Desenfornador motors is inhibited. 
• Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and chimney 
fans). 
• Burners shut off. 
  
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F004-520SBE1 Falha do Botão de Paragem de Emergência do Painel Principal 
Cause: Main electrical panel e-stop button malfunction 
 
Reaction:  
• Automatic and manual operation of the Enfornador and Desenfornador motors is inhibited. 
• Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and chimney 
fans). 
• Burners shut off. 
  
Remedy:  
• Check the wiring connections. 


--- PAGE 43 ---
       
43/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• Inspect the integrity of the emergency button. 
• Verify the integrity of the cable. 
 
F005- Falha do Botão de Paragem de Emergência do HMI 
Cause: HMI panel e-stop button malfunction 
 
Reaction:  
• Automatic and manual operation of the Enfornador and Desenfornador motors is inhibited. 
• Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and chimney 
fans). 
• Burners shut off. 
  
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the emergency button. 
• Verify the integrity of the cable. 
 
 
F011-52QD1 Disjuntor do Painel Principal para Luzes & Tomadas 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction: Main panel internal lights off and sockets not powered. 
 
Remedy:  
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires. 
• Check the integrity of the devices connected to the protection. 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F012-53QF1 Disjuntor de Alimentação do Medidor de Energia 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction: energy meter not powered. 
 
Remedy:  
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 


--- PAGE 44 ---
       
44/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F013-55QF1 Disjuntor das Luzes de Presença de Tensão do Painel Principal 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction: lights off. 
 
Remedy:  
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F014-56FU1 Supressores de Pico de Tensão Desarmado 
Cause: overvoltage protection tripped. 
 
Reaction:  
 
Remedy: Check for electrical problems on the line.  
 
 
F015-57QF2 Disjuntor da Unidade de Ar Condicionado do Painel Principal 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction: main panel air condition unit off. 
 
Remedy:  
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F017-62QF1 Falha do Interruptor de Circuito Eletrônico 1 
Cause: one or more channels tripped due to overcurrent or short circuit. 
 
Reaction: Enfornador, Forno and Desenfornador motors automatic and manual running inhibited 


--- PAGE 45 ---
       
45/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
 
Remedy: Once the channels in alarm has been identified through the LEDs, it is possible to: 
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F018-63QF1 Falha do Interruptor de Circuito Eletrônico 2 
Cause: one or more channels tripped due to overcurrent or short circuit. 
 
Reaction: Enfornador, Forno and Desenfornador motors automatic and manual running inhibited 
 
 
Remedy: Once the channels in alarm has been identified through the LEDs, it is possible to: 
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F021-506B7 Falha de Comunicação do Leitor de Nível de Acesso do Painel Principal 
Cause: missing PROFINET communication with the node. 
 
Reaction: HMI access keys reading is not possible. 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F022-875B7 Falha de Comunicação do Leitor de Nível de Acesso do Painel HMI 
Cause: missing PROFINET communication with the node. 
 
Reaction: HMI access keys reading is not possible. 
 
Remedy:  
• Check the ethernet cable;  


--- PAGE 46 ---
       
46/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• Check if the ethernet node is powered. 
 
 
F023-Falha de Comunicação do PN/PN Coupler da Máquina a Montante 
Cause: missing PROFINET communication with the node. 
 
Reaction: no data exchange with the upstream line, the Enfornador machine may be behaving abnormally. 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F024-Falha de Comunicação do PN/PN Coupler da Máquina a Jusante 
Cause: missing PROFINET communication with the node. 
 
Reaction: no data exchange with the downstream line, the Desenfornador machine may be behaving abnormally. 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F031-Botão de Paragem de Emergência da Máquina a Montante Pressionado 
Cause: e-stop pressed. 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F033-Falha de Botão de Paragem de Emergência da Máquina a Montante 
Cause: e-stop button malfunction 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the emergency button. 


--- PAGE 47 ---
       
47/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• Verify the integrity of the cable. 
 
 
F035-530KM5_6 Falha do Circuito EM 1 da Máquina a Montante 
Cause: safety output malfunction 
 
Reaction: Outputs switched to the safe state. 
 
Remedy:  
• Check for the possible presence of external potentials on the output terminals. 
• Check the wiring connections to the safety contactors. 
• Check for contactors overload. 
• Replace the safety digital output module. 
 
F036-530KM7_8 Falha do Circuito EM da Máquina a Jusante 
Cause: safety output malfunction 
 
Reaction: Outputs switched to the safe state. 
 
Remedy:  
• Check for the possible presence of external potentials on the output terminals. 
• Check the wiring connections to the safety contactors. 
• Check for contactors overload. 
• Replace the safety digital output module. 
 
 
F037-531KM1_2 Falha do Circuito EM 2 da Máquina a Montante 
Cause: safety output malfunction 
 
Reaction: Outputs switched to the safe state. 
 
Remedy:  
• Check for the possible presence of external potentials on the output terminals. 
• Check the wiring connections to the safety contactors. 
• Check for contactors overload. 
• Replace the safety digital output module. 
 
 
F038-530KM5_6 Falha de Feedback do Circuito EM 1 da Máquina a Montante 


--- PAGE 48 ---
       
48/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
Cause: the state of one or both safety contactors does not match the state of the corresponding safety outputs 
 
Reaction: safety contactors switched to the safe state. 
 
Remedy:  
• Inspect the integrity of the contactors.  
• Check the wiring connections for the safety contactors. 
 
 
F039-530KM7_8 Falha de Feedback do Circuito EM da Máquina a Jusante 
Cause: the state of one or both safety contactors does not match the state of the corresponding safety outputs 
 
Reaction: safety contactors switched to the safe state. 
 
Remedy:  
• Inspect the integrity of the contactors.  
• Check the wiring connections for the safety contactors. 
 
 
F040-531KM1_2 Falha de Feedback do Circuito EM 2 da Máquina a Montante 
Cause: the state of one or both safety contactors does not match the state of the corresponding safety outputs 
 
Reaction: safety contactors switched to the safe state. 
 
Remedy:  
• Inspect the integrity of the contactors.  
• Check the wiring connections for the safety contactors. 
 
 
F041-Porta da Área de Limpeza Aberta 
Cause: Kortlever brush area door open. 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy: Check the status of the machine, ensure no personnel are inside or nearby, and close the door 
 
 
F042-Falha da Porta da Área de Limpeza 
Cause: Kortlever brush area door malfunction 


--- PAGE 49 ---
       
49/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the door sensor. 
• Verify the integrity of the cable. 


--- PAGE 50 ---
       
50/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
6.2 OVEN LOADER 
F1001-Circuito EM do Enfornador Desligado 
Cause:  
• Main electrical panel e-stop pressed; 
• HMI panel e-stop pressed; 
• Oven loader e-stop button pressed; 
• Oven loader doors opened. 
• Oven e-stop button pressed; 
• Upstream machine e-stop button pressed; 
• Peelboards cleaning area door opened. 
 
Reaction: Enfornador motors automatic and manual running inhibited. 
 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F1002-521SBE1 Botão de Paragem de Emergência do Portão Lateral de Serviço do Enfornador Pressionado 
Cause: e-stop button pressed 
Reaction: Enfornador motors automatic and manual running inhibited. 
 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F1003-521SBE3 Botão de Paragem de Emergência do Portão Lateral Oposto 1 do Enfornador Pressionado 
Cause: e-stop button pressed 
Reaction: Enfornador motors automatic and manual running inhibited. 
 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F1004-521SBE5 Botão de Paragem de Emergência do Portão Lateral Oposto 2 do Enfornador Pressionado 
Cause: e-stop button pressed 
Reaction: Enfornador motors automatic and manual running inhibited. 
 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 


--- PAGE 51 ---
       
51/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
F1005-532SQE1 Porta Lado L13 do Enfornador Aberta 
Cause: door open 
 
Reaction: Enfornador motors automatic and manual running inhibited. 
 
Remedy: Check the status of the machine, ensure no personnel are inside or nearby, and close the door 
 
 
F1006-532SQE3 Porta 1 Lado PP1 do Enfornador Aberta 
Cause: door open 
 
Reaction: Enfornador motors automatic and manual running inhibited. 
 
Remedy: Check the status of the machine, ensure no personnel are inside or nearby, and close the door 
 
 
F1007-532SQE5 Porta 2 Lado PP1 do Enfornador Aberta 
Cause: door open 
 
Reaction: Enfornador motors automatic and manual running inhibited. 
 
Remedy: Check the status of the machine, ensure no personnel are inside or nearby, and close the door 
 
 
F1011-521SBE1 Falha do Botão de Paragem de Emergência da Porta Lado L13 do Enfornador 
Cause: e-stop button malfunction 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the emergency button. 
• Verify the integrity of the cable. 
 
 
F1012-521SBE3 Falha do Botão de Paragem de Emergência da Porta 1 Lado PP1 do Enfornador 
Cause: e-stop button malfunction 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 


--- PAGE 52 ---
       
52/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the emergency button. 
• Verify the integrity of the cable. 
 
 
F1013-521SBE5 Falha do Botão de Paragem de Emergência da Porta 2 Lado PP1 do Enfornador 
Cause: e-stop button malfunction 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the emergency button. 
• Verify the integrity of the cable. 
 
 
F1014-532SQE1 Falha da Porta lado L13 do Enfornador 
Cause: door malfunction 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the door interlock. 
• Verify the integrity of the cable. 
 
 
F1015-532SQE3 Falha da Porta 1 lado PP1 do Enfornador 
Cause: door malfunction 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the door interlock. 
• Verify the integrity of the cable. 
 


--- PAGE 53 ---
       
53/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
F1016-532SQE5 Falha da Porta 2 lado PP1 do Enfornador 
Cause: door malfunction 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the door interlock. 
• Verify the integrity of the cable. 
 
 
F1021-1080M Falha de Comunicação do Bloco IO-Link Master do Enfornador 
Cause: missing PROFINET communication with the node. 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F1031-1080SP0 Interruptor de Pressão Pneumático do Enfornador 
Cause: Enfornador pneumatic box air pressure below the limit value. 
 
Reaction:  the Enfornador machine may be behaving abnormally. 
 
Remedy:  
• Ensure the main valve of the pneumatic group is open. 
• Verify that the correct air pressure is supplied to the pneumatic group. 
• Check for issues with the main air pipe of the pneumatic group. 
 
 
F1036-140QM1 Disjuntor da Fonte de Alimentação JB2 do Enfornador 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction: remote panel JB2 is not fully powered, automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  


--- PAGE 54 ---
       
54/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F1041-XCJB2 JB2 Enfornador Desconectado 
Cause: remote panel JB2 connector XCJB2 or XCJB2.1 unplugged. 
 
Reaction: automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy: Plug in the connectors properly. 
 
 
F1042-120M2 Transportador de Rolos de Alimentação ENFORNADOR: XC120 Desconectado 
Cause: motor connector unplugged. 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy: Plug in the connectors properly. 
 
 
F1043-122M2 Transportador de Rolos de Saída do ENFORNADOR: XC122 Desconectado 
Cause: motor connector unplugged. 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy: Plug in the connectors properly. 
 
 
F1044-1081SF11 Pá do ENFORNADOR Não Está na Posição de Trabalho 
Cause: Pà do Enfornador is not on the working limit switch 
 
Reaction: automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  
• Check that the oven loader is correctly positioned on the limit switch. 
• Check the correct position of the working limit switch. 
• Check the integrity of the limit switch. 


--- PAGE 55 ---
       
55/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
 
F1045-1001SF10 Tela Intermédia do ENFORNADOR Não Está na Posição de Trabalho 
Cause: Tela intermedia do Enfornador is not on the working limit switch 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy:  
• Check that the belt is correctly positioned on the limit switch. 
• Check the correct position of the working limit switch. 
• Check the integrity of the limit switch. 
 
 
F1046-766M2 OVEN_L Infeed Peg Chain Torque Limit Reached 
Cause: motor torque safety limit reached. 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy:  
• Check for peelboard jam. 
• Inspect for mechanical issues. 
 
 
F1047-768M2 OVEN_L Outfeed Peg Chain Torque Limit Reached 
Cause: motor torque safety limit reached. 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy:  
• Check for peelboard jam. 
• Inspect for mechanical issues. 
 
 
F1048-770M2 OVEN_L Wing FWD/BWD Movement Torque Limit Reached 
Cause: motor torque safety limit reached. 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy:  


--- PAGE 56 ---
       
56/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• Check for product jam. 
• Inspect for mechanical issues. 
 
F1049-772M2 Limite de Torque da Tela da Pá do ENFORNADOR Atingido 
Cause: motor torque safety limit reached. 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy:  
• Check for peelborad/product jam. 
• Inspect for mechanical issues. 
 
 
F1050-774M2 Limite de Torque do Movimento CIMA/BAIXO da Pá do ENFORNADOR Atingido 
Cause: motor torque safety limit reached. 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy:  
• Check for peelborad/product jam. 
• Inspect for mechanical issues. 
 
 
F1051-1081SQ7 Barreira do Transportador de Rolos de Alimentação ENFORNADOR Engatada 
Cause: roller conveyor entry sensor barrier occupied during peg chain movement. 
 
Reaction: automatic operation inhibited for infeed peg chain motor 766M2. 
 
Remedy: remove the obstruction from the sensor barrier on the roller conveyor. 
 
 
F1052-1081SQ7 Grupo das Bandejas do ENFORNADOR Não Está Correto 
Cause: more than three peelboards on the enfornador infeed roller conveyor during group formation. 
 
Reaction: automatic operation inhibited for roller conveyor motor 120M2. 
 
Remedy: remove the extra peelboard. 
 
 


--- PAGE 57 ---
       
57/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
F1053-Tempo Limite de Transferência do Transportador de Rolos de Saída do ENFORNADOR 
Cause: maximum time reached for transferring peelboard to the peg chain on the enfornador outfeed roller conveyor. 
Reaction: automatic operation inhibited for roller conveyor motor 122M2. 
 
Remedy:  
• Check for peelborad jam. 
• Inspect for mechanical issues. 
 
 
F1054-771SF1 Interruptor de Limite Positivo do Movimento FRENTE/ATRÁS da Pá do ENFORNADOR 
Cause: safety overtravel limit switch reached. 
 
Reaction: automatic operation inhibited for the corresponding motor. 
 
Remedy:  
• Check the set position values for the movement. 
• Inspect for mechanical issues. 
• Check the wiring of the limit switch. 
• Check the integrity of the limit switch. 
Once resolved, activate the manual cycle for the Enfornador machine and move the motor in the opposite direction using 
the manual commands. 
 
 
F1055-771SF3 Interruptor de Limite Negativo do Movimento FRENTE/ATRÁS da Pá do ENFORNADOR 
Cause: safety overtravel limit switch reached. 
 
Reaction: automatic operation inhibited for the corresponding motor. 
 
Remedy:  
• Check the set position values for the movement. 
• Inspect for mechanical issues. 
• Check the wiring of the limit switch. 
• Check the integrity of the limit switch. 
Once resolved, activate the manual cycle for the Enfornador machine and move the motor in the opposite direction using 
the manual commands. 
 
 
F1056-773SF1 Interruptor de Limite Positivo da Correia da Pá do ENFORNADOR 
Cause: safety overtravel limit switch reached. 


--- PAGE 58 ---
       
58/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
Reaction: automatic operation inhibited for the corresponding motor. 
 
Remedy:  
• Check the set position values for the movement. 
• Inspect for mechanical issues. 
• Check the wiring of the limit switch. 
• Check the integrity of the limit switch. 
Once resolved, activate the manual cycle for the Enfornador machine and move the motor in the opposite direction using 
the manual commands. 
 
 
F1057-773SF3 Interruptor de Limite Negativo da Correia da Pá do ENFORNADOR 
Cause: safety overtravel limit switch reached. 
 
Reaction: automatic operation inhibited for the corresponding motor. 
 
Remedy:  
• Check the set position values for the movement. 
• Inspect for mechanical issues. 
• Check the wiring of the limit switch. 
• Check the integrity of the limit switch. 
Once resolved, activate the manual cycle for the Enfornador machine and move the motor in the opposite direction using 
the manual commands. 
 
 
F1058-775SF1 Interruptor de Limite Positivo do Movimento CIMA/BAIXO da Pá do ENFORNADOR 
Cause: safety overtravel limit switch reached. 
 
Reaction: automatic operation inhibited for the corresponding motor. 
 
Remedy:  
• Check the set position values for the movement. 
• Inspect for mechanical issues. 
• Check the wiring of the limit switch. 
• Check the integrity of the limit switch. 
Once resolved, activate the manual cycle for the Enfornador machine and move the motor in the opposite direction using 
the manual commands. 
 


--- PAGE 59 ---
       
59/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
F1059-775SF3 Interruptor de Limite Negativo do Movimento CIMA/BAIXO da Pá do ENFORNADOR 
Cause: safety overtravel limit switch reached. 
 
Reaction: automatic operation inhibited for the corresponding motor. 
 
Remedy:  
• Check the set position values for the movement. 
• Inspect for mechanical issues. 
• Check the wiring of the limit switch. 
• Check the integrity of the limit switch. 
Once resolved, activate the manual cycle for the Enfornador machine and move the motor in the opposite direction using 
the manual commands. 
 
 
F1060-1082SQ8 Tempo Limite de Subida da Tela Intermédia do ENFORNADOR 
Cause: maximum time reached for raising the nosebar of the intermediate belt. 
 
Reaction: the belt may be behaving abnormally. 
 
Remedy:  
• Check for mechanical problems. 
• Check for issues with the air supply and pipes for the cylinders. 
• Check the position, integrity, and wiring of the magnetic detection sensor. 
 
 
F1061-1082SQ9 Tempo Limite de Descida da Tela Intermédia do ENFORNADOR 
Cause: maximum time reached for lowering the nosebar of the intermediate belt. 
 
Reaction: the belt may be behaving abnormally. 
 
Remedy:  
• Check for mechanical problems. 
• Check for issues with the air supply and pipes for the cylinders. 
• Check the position, integrity, and wiring of the magnetic detection sensor. 
 
 
F1101-1081S Falha de Comunicação do Hub Digital IO do ENFORNADOR 
Cause: missing IO-Link communication with the node. 


--- PAGE 60 ---
       
60/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F1102-1082S Falha de Comunicação do Hub Digital IO do ENFORNADOR 
Cause: missing IO-Link communication with the node. 
 
Reaction: Automatic and manual operation of the Enfornador motors is inhibited. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F1103-1080SP0 Falha de Comunicação do Interruptor de Pressão IO-Link do ENFORNADOR 
Cause: missing IO-Link communication with the node. 
 
Reaction: Enfornador machine may be behaving abnormally 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 


--- PAGE 61 ---
       
61/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
6.3 OVEN 
F2001-Circuito EM FORNO Desligado 
Cause:  
• Main electrical panel e-stop pressed; 
• HMI panel e-stop pressed; 
• Oven e-stop button pressed; 
 
Reaction: Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and 
chimney fans). 
 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F2003-950SBE3 Botão de Paragem de Emergência do Lado Oposto de Entrada do FORNO Pressionado 
Cause: e-stop button pressed 
 
Reaction: Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and 
chimney fans). 
 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F2004-950SBE1 Botão de Paragem de Emergência do Lado de Serviço de Entrada do FORNO Pressionado 
Cause: e-stop button pressed 
 
Reaction: Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and 
chimney fans). 
 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F2005-950SBE6 Botão de Paragem de Emergência do Lado Oposto de Saída do FORNO Pressionado 
Cause: e-stop button pressed 
 
Reaction: Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and 
chimney fans). 
 


--- PAGE 62 ---
       
62/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F2006-950SBE5 Botão de Paragem de Emergência do Lado de Serviço de Saída do FORNO Pressionado 
Cause: e-stop button pressed 
 
Reaction: Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and 
chimney fans). 
 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F2011-950SBE3 Falha do Botão de Paragem de Emergência do Lado Oposto de Entrada do FORNO 
Cause: e-stop button malfunction 
 
Reaction: Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and 
chimney fans). 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the emergency button. 
• Verify the integrity of the cable. 
 
 
F2012-950SBE1 Falha do Botão de Paragem de Emergência do Lado de Serviço de Entrada do FORNO 
Cause: e-stop button malfunction 
 
Reaction: Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and 
chimney fans). 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the emergency button. 
• Verify the integrity of the cable. 
 
 
F2013-950SBE6 Falha do Botão de Paragem de Emergência do Lado Oposto de Saída do FORNO 
Cause: e-stop button malfunction 
 


--- PAGE 63 ---
       
63/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
Reaction: Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and 
chimney fans). 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the emergency button. 
• Verify the integrity of the cable. 
 
 
F2014-950SBE5 Falha do Botão de Paragem de Emergência do Lado de Serviço de Saída do FORNO 
Cause: e-stop button malfunction 
 
Reaction: Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and 
chimney fans). 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the emergency button. 
• Verify the integrity of the cable. 
 
 
F2015-530KM1_2 Falha do Circuito EM Ch1 do FORNO 
Cause: safety output malfunction 
 
Reaction: Outputs switched to the safe state. 
 
Remedy:  
• Check for the possible presence of external potentials on the output terminals. 
• Check the wiring connections to the safety contactors. 
• Check for contactors overload. 
• Replace the safety digital output module. 
 
 
F2016-530KM3_4 Falha do Circuito EM Ch2 do FORNO 
Cause: safety output malfunction 
 
Reaction: Outputs switched to the safe state. 
 
Remedy:  


--- PAGE 64 ---
       
64/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• Check for the possible presence of external potentials on the output terminals. 
• Check the wiring connections to the safety contactors. 
• Check for contactors overload. 
• Replace the safety digital output module. 
 
 
F2017- Falha de Feedback do Circuito EM do FORNO 
Cause: the state of one or both safety contactors does not match the state of the corresponding safety outputs 
 
Reaction: safety contactors switched to the safe state. 
 
Remedy:  
• Inspect the integrity of the contactors.  
• Check the wiring connections for the safety contactors. 
 
 
F2021-1000M Falha de Comunicação do Bloco IO-Link Master de Entrada do FORNO 
Cause: missing PROFINET communication with the node. 
 
Reaction:  
• Automatic and manual operation of the oven stones chain motor 100M1 is inhibited. 
• Automatic and manual operation of the tensioning pump 130M1 motor is inhibited. 
• Automatic and manual operation of the lubrication pump motor 132M1 is inhibited. 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F2022-1020M Falha de Comunicação do Bloco IO-Link Master das Zonas 1,2 do FORNO 
Cause: missing PROFINET communication with the node. 
 
Reaction: Buner zone 1 shut off. 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 


--- PAGE 65 ---
       
65/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
F2023-1040M Falha de Comunicação do Bloco IO-Link Master das Zonas 3,4,5,6 do FORNO 
Cause: missing PROFINET communication with the node. 
 
Reaction: Buner zone 3 shut off. 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F2024-1060M Falha de Comunicação do Bloco IO-Link Master de Saída do FORNO 
Cause: missing PROFINET communication with the node. 
 
Reaction:  
• Automatic and manual operation of the stones cleaning brush motor 102M1 is inhibited. 
• Automatic and manual operation of the cleaning brush actuator 80U1 is inhibited. 
• Automatic and manual operation of the cleaning brush belt motor 104M1 is inhibited. 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F2025-1030E Falha de Comunicação do Bloco Analógico de Válvulas das Zonas 1,2,3 do FORNO 
Cause: missing PROFINET communication with the node. 
 
Reaction: corresponding dampers not commanded, Forno machine may be behaving abnormally 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F2026-1031E Falha de Comunicação do Bloco Analógico de Válvulas das Zonas 1,2,3 do FORNO 
Cause: missing PROFINET communication with the node. 
 
Reaction: corresponding dampers not commanded, Forno machine may be behaving abnormally 
 
Remedy:  


--- PAGE 66 ---
       
66/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F2027-1032E Falha de Comunicação do Bloco Analógico de Válvulas das Zonas 1,2,3 do FORNO 
Cause: missing PROFINET communication with the node. 
 
Reaction: corresponding dampers not commanded, Forno machine may be behaving abnormally 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F2028-1050E Falha de Comunicação do Bloco Analógico de Válvulas das Zonas 4,5,6 do FORNO 
Cause: missing PROFINET communication with the node. 
 
Reaction: corresponding dampers not commanded, Forno machine may be behaving abnormally 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F2029-1051E Falha de Comunicação do Bloco Analógico de Válvulas das Zonas 4,5,6 do FORNO 
Cause: missing PROFINET communication with the node. 
 
Reaction: corresponding dampers not commanded, Forno machine may be behaving abnormally 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F2030-1052E Falha de Comunicação do Bloco Analógico de Válvulas das Zonas 4,5,6 do FORNO 
Cause: missing PROFINET communication with the node. 
 
Reaction: corresponding dampers not commanded, Forno machine may be behaving abnormally 
 


--- PAGE 67 ---
       
67/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F2031-950F Falha de Comunicação do Bloco Safety do FORNO 
Cause: missing PROFINET communication with the node. 
 
Reaction: Automatic and manual operation of the Forno motors is inhibited (except for recirculation, burners and 
chimney fans). 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
F2036-60QF1_2 Disjuntor da Fonte de Alimentação 24VAC dos Válvulas do FORNO 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction: corresponding dampers not powered, Forno machine may be behaving abnormally 
 
Remedy:  
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F2037-65QF1 Disjuntor da Fonte de Alimentação dos Atuadores do FORNO 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction: Automatic and manual operation of the stones cleaning brush actuator 80U1 is inhibited. 
 
Remedy:  
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 


--- PAGE 68 ---
       
68/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
F2038-70QF2 Disjuntor da Zona de Emergência do FORNO 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction:  
• Automatic and manual operation of the tensioning pump motor 130M1 is inhibited. 
• Automatic and manual operation of the lubrication pump motor 132M1 is inhibited. 
 
Remedy:  
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F2041-80U1 Atuador da Escova de Pedras do FORNO: XC80 Desconectado 
Cause: actuator connector unplugged. 
 
Reaction: automatic and manual operation for the corresponding actuator is inhibited. 
 
Remedy: plug in the connectors properly. 
 
 
F2042-102M2 Escova de Pedras do FORNO: XC102 Desconectada 
Cause: motor connector unplugged. 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy: plug in the connectors properly. 
 
 
F2043-104M2 Tela da Escova de Limpeza do FORNO: X104 Desconectada 
Cause: motor connector unplugged. 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy: plug in the connectors properly. 
 
 
F2101-150KA5 Falha do Queimador 150EBR0 Zona 1 


--- PAGE 69 ---
       
69/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
Cause: burner zone 1 fault.  
 
Reaction: burner zone 1 shut off. 
 
Remedy:  
• 
Check the error code displayed on the unit and refer to its manual for the cause and solution. 
 
 
F2102-715RST1 Temperatura Perigosa do Queimador 150EBR0 da Zona 1 (Jumo) 
Cause: zone 1 combustion chamber temperature exceeded the safety limit. 
 
Reaction: burner zone 1 shut off. 
 
Remedy:  
• Reduce the temperature setpoint for the Zone 1 combustion chamber from the recipe. 
• Check the proper operation of the safety temperature thermocouple. 
• Check the proper operation of the burner. 
 
 
F2103-1021SQ0 Controle de Rotação Ventilador de Recirculação de Fumos Quentes 114M2 Zona 1 
Cause: the motor is running but the fan is not. 
 
Reaction: burner zone 1 shut off. 
 
Remedy:  
• Check the trapezoidal belt of the motor-fan transmission. 
• Check the integrity and wiring of the fan rotation detection sensor. 
 
 
F2104-150EBR0 Sobretemperatura do Queimador Zona 1 
Cause: zone 1 combustion chamber temperature exceeded the safety limit. 
 
Reaction: burner zone 1 shut off. 
 
Remedy:  
• Reduce the temperature setpoint for the Zone 1 combustion chamber from the recipe. 
• Check the proper operation of the sent temperature thermocouple. 
• Check the proper operation of the burner. 
 


--- PAGE 70 ---
       
70/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
F2105-150QF4 Disjuntor da Fonte de Alimentação do Queimador Zona 1 150EBR0 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction: zone 1 burner main panel not powered, burner shut off. 
 
Remedy:  
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F2106-Bloqueio do Filtro do Ventilador do Queimador da Zona 1 
Cause: combustion air fan filters for burner zone 1 clogged. 
 
Reaction: burner in zone 1 may be behaving abnormally. 
 
Remedy:  
• Clean the filters. 
• Check the integrity and wiring of the pressure switch sensor. 
• Verify the correct set pressure value for the pressure switch 
 
 
F2107-160KA5 Falha do Queimador 160EBR0 Zona 3 
Cause: burner zone 3 fault.  
 
Reaction: burner zone 3 shut off. 
 
Remedy:  
• 
Check the error code displayed on the unit and refer to its manual for the cause and solution. 
 
 
F2108-716RST1 Temperatura Perigosa do Queimador 150EBR0 da Zona 3 (Jumo) 
Cause: zone 3 combustion chamber temperature exceeded the safety limit. 
 
Reaction: burner zone 3 shut off. 
 
Remedy:  


--- PAGE 71 ---
       
71/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• Reduce the temperature setpoint for the Zone 3 combustion chamber from the recipe. 
• Check the proper operation of the safety temperature thermocouple. 
• Check the proper operation of the burner. 
 
 
F2109-1041SQ0 Controle de Rotação Ventilador de Recirculação de Fumos Quentes 116M2 Zona 3 
Cause: the motor is running but the fan is not. 
 
Reaction: burner zone 3 shut off. 
 
Remedy:  
• Check the trapezoidal belt of the motor-fan transmission. 
• Check the integrity and wiring of the fan rotation detection sensor. 
 
 
F2110-160EBR0 Sobretemperatura do Queimador Zona 3 
Cause: zone 3 combustion chamber temperature exceeded the safety limit. 
 
Reaction: burner zone 3 shut off. 
 
Remedy:  
• Reduce the temperature setpoint for the Zone 3 combustion chamber from the recipe. 
• Check the proper operation of the sent temperature thermocouple. 
• Check the proper operation of the burner. 
 
 
F2111-160QF4 Disjuntor da Fonte de Alimentação do Queimador Zona 3 160EBR0 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction: zone 3 burner main panel not powered, burner shut off. 
 
Remedy:  
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F2112-Bloqueio do Filtro do Ventilador do Queimador da Zona 3 


--- PAGE 72 ---
       
72/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
Cause: combustion air fan filters for burner zone 3 clogged. 
 
Reaction: burner in zone 3 may be behaving abnormally. 
 
Remedy:  
• Clean the filters. 
• Check the integrity and wiring of the pressure switch sensor. 
• Verify the correct set pressure value for the pressure switch 
 
 
F2120-130M2 Nível de Tensionamento do FORNO Abaixo dos Limites de Segurança 
Cause: oven stone chains tensioning pressure is below the limit. 
 
Reaction: automatic and manual operation of the oven stone chains drive motor 100M1 is inhibited. 
 
Remedy: check for issues with the tensioning hydraulic pump. 
 
 
F2121-130M2 Tempo de Funcionamento da Bomba de Tensionamento do FORNO Muito Longo 
Cause: excessive operation time or too frequent activations of the tensioning pump. 
 
Reaction: automatic and manual operation of the tensioning pump motor 130M1 is inhibited. 
 
Remedy: check for issues with the tensioning hydraulic pump. 
 
 
F2122-1001SF1 Detecção de Elongação da Corrente de Pedras do FORNO (Lado de Serviço) 
Cause: hydraulic tensioning cylinder stroke end reached. 
 
Reaction: the oven stone chains may be behaving abnormally. 
 
Remedy:  
• Remove one or more chain link. 
• Check the integrity and wiring of the limit switch sensor. 
 
 
F2123-1001SF2 Detecção de Elongação da Corrente de Pedras do FORNO (Lado Oposto) 
Cause: hydraulic tensioning cylinder stroke end reached. 
 


--- PAGE 73 ---
       
73/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
Reaction: the oven stone chains may be behaving abnormally. 
 
Remedy:  
• Remove one or more chain link. 
• Check the integrity and wiring of the limit switch sensor. 
 
 
F2129-1001SL4 Nível de Óleo de Lubrificação das Correntes de Pedras do FORNO 
Cause: lack of oil for chain lubrication. 
 
Reaction: automatic and manual operation of the lubrication pump motor 132M1 is inhibited. 
 
Remedy:  
• 
Fill up the oil tank. 
• 
Check the integrity and wiring of the level sensor. 
 
 
F2130-1001SP3 Interruptor de Pressão de Lubrificação das Correntes de Pedras do FORNO 
Cause: low oil pressure with the pump running. 
 
Reaction: lubrication may be functioning abnormally. 
 
Remedy:  
• Check for issues with the lubrication pump. 
• Check the integrity and wiring of the sensor sensor. 
 
 
F2131-Sobretemperatura Zona 1 
Cause: zone 1 baking chamber temperature exceeds the memo temperature recipe setpoint. 
 
Reaction: zone dampers automatically adjusted in an attempt to decrease the temperature. 
 
Remedy:  
• Increase the memo SP temperature in the recipe. 
• Decrease zone 1 combustion chamber recipe setpoint. 
• Load the oven with the product if it is empty. 
 
 
F2132-Sobretemperatura Zona 2 
Cause: zone 2 baking chamber temperature exceeds the memo temperature recipe setpoint. 


--- PAGE 74 ---
       
74/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
Reaction: zone dampers automatically adjusted in an attempt to decrease the temperature. 
 
Remedy:  
• Increase the memo SP temperature in the recipe. 
• Decrease zone 2 combustion chamber recipe setpoint. 
• Load the oven with the product if it is empty. 
 
 
F2133-Sobretemperatura Zona 3 
Cause: zone 3 baking chamber temperature exceeds the memo temperature recipe setpoint. 
 
Reaction: zone dampers automatically adjusted in an attempt to decrease the temperature. 
 
Remedy:  
• Increase the memo SP temperature in the recipe. 
• Decrease zone 3 combustion chamber recipe setpoint. 
• Load the oven with the product if it is empty. 
 
 
F2134-Sobretemperatura Zona 4 
Cause: zone 4 baking chamber temperature exceeds the memo temperature recipe setpoint. 
 
Reaction: zone dampers automatically adjusted in an attempt to decrease the temperature. 
 
Remedy:  
• Increase the memo SP temperature in the recipe. 
• Decrease zone 4 combustion chamber recipe setpoint. 
• Load the oven with the product if it is empty. 
 
 
F2135-Sobretemperatura Zona 5 
Cause: zone 5 baking chamber temperature exceeds the memo temperature recipe setpoint. 
 
Reaction: zone dampers automatically adjusted in an attempt to decrease the temperature. 
 
Remedy:  
• Increase the memo SP temperature in the recipe. 
• Decrease zone 5 combustion chamber recipe setpoint. 
• Load the oven with the product if it is empty. 
 
 


--- PAGE 75 ---
       
75/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
F2136-Sobretemperatura Zona 6 
Cause: zone 6 baking chamber temperature exceeds the memo temperature recipe setpoint. 
 
Reaction: zone dampers automatically adjusted in an attempt to decrease the temperature. 
 
Remedy:  
• Increase the memo SP temperature in the recipe. 
• Decrease zone 6 combustion chamber recipe setpoint. 
• Load the oven with the product if it is empty. 
 
 
F2141-Grupo de Escovas Não Está na Posição de Trabalho 
Cause: stones cleaning group is not on the working limit switch 
 
Reaction:  
• Automatic and manual operation of the stones cleaning brush motor 102M1 is inhibited. 
• Automatic and manual operation of the cleaning brush actuator 80U1 is inhibited. 
• Automatic and manual operation of the cleaning brush belt motor 104M1 is inhibited. 
 
Remedy:  
• Check that the group is correctly positioned on the limit switch. 
• Check the correct position of the working limit switch. 
• Check the integrity and wiring of the limit switch. 
 
 
F2142-Posição Limite Superior da Escova de Limpeza Atingida 
Cause: reached the working limit of the stone cleaning brush. 
 
Reaction: automatic and manual operation of the stones cleaning brush motor 102M1 is inhibited. 
 
Remedy:  
• Reduce the working position value from the HMI. 
• Replace the brush. 
• Check the correct position of the limit switch. 
• Check the integrity and wiring of the limit switch. 
 
 
F2144-Lubrificação das Correntes de Pedras do FORNO Concluída (Levantar Sistema de Lubrificação) 
Cause: lubrication cycle completed. 
 


--- PAGE 76 ---
       
76/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
Reaction: lubrication pump stops. 
 
Remedy: lift the lubrication wheels resting on the chains. 
 
 
F2151-1001S Falha de Comunicação do Hub Digital de Entrada do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction: Automatic and manual operation for the lubrication pump motor 132M1 is inhibited. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F2152-1000PT1 Falha de Comunicação do Sensor de Temperatura das Pedras do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction: the stone temperature displayed on the HMI may not be correct. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F2153-1000SPA2 Falha de Comunicação do Sensor de Pressão de Tensionamento do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction:  
• Automatic and manual operation of the oven stones chains drive motor 100M1 is inhibited. 
• Automatic and manual operation of the tensioning pump motor 130M1 is inhibited. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 


--- PAGE 77 ---
       
77/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
F2154-1021S Falha de Comunicação do Hub Digital das Zonas 1,2 do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction: burner zone 1 shut off. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F2155-1022S Falha de Comunicação do Hub Analógico das Zonas 1,2 do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction: burner zone 1 shut off. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F2156-1020U2 Falha de Comunicação do Hub Analógico do Queimador Z1 do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction: burner zone 1 shut off. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F2157-1020TLI0 Falha de Comunicação da Torre de Sinalização de Entrada do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction: lights and buzzer off. 
 


--- PAGE 78 ---
       
78/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F2158-1041S Falha de Comunicação do Hub Digital das Zonas 3,4,5,6 do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction: burner zone 3 shut off. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F2159-1042S Falha de Comunicação do Hub Analógico das Zonas 3,4,5,6 do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction: burner zone 3 shut off. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F2160-1043S Falha de Comunicação do Hub Analógico das Zonas 3,4,5,6 do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction: burner zone 3 shut off. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 


--- PAGE 79 ---
       
79/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
F2161-1040U3 Falha de Comunicação do Hub Analógico do Queimador Z3 do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction: burner zone 3 shut off. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F2162-1040TLI9 OVEN Outfeed Signaling Tower Communication Fault 
Cause: missing IO-Link communication with the node. 
 
Reaction: lights and buzzer off. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F2163-1061S Falha de Comunicação do Hub Digital de Saída do FORNO 
Cause: missing IO-Link communication with the node. 
 
Reaction:  
• Automatic and manual operation of the stones cleaning brush motor 102M1 is inhibited. 
• Automatic and manual operation of the cleaning brush actuator 80U1 is inhibited. 
• Automatic and manual operation of the cleaning brush belt motor 104M1 is inhibited. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 
 
F2164-80MY4 Falha de Comunicação do Hub Analógico do Atuador da Escova do FORNO 
Cause: missing IO-Link communication with the node. 
 


--- PAGE 80 ---
       
80/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
Reaction: automatic and manual operation of the cleaning brush actuator 80U1 is inhibited. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 


--- PAGE 81 ---
       
81/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
6.4 OVEN UNLOADER 
F3001-Circuito EM do DESENFORNADOR Desligado 
Cause:  
• Main electrical panel e-stop pressed; 
• HMI panel e-stop pressed; 
• Oven e-stop button pressed; 
• Oven unloader e-stop button pressed; 
• Oven unloader door opened. 
 
Reaction: automatic and manual operation of the Desenfornador motors is inhibited  
 
Remedy: checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F3002-521SBE7 Botão de Paragem de Emergência da Porta lado PP1 do DESENFORNADOR Pressionado 
Cause: e-stop button pressed 
 
Reaction: automatic and manual operation of the Desenfornador motors is inhibited  
 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F3003-522SBE1 Botão de Paragem de Emergência da Porta Lado L13 do DESENFORNADOR Pressionado 
Cause: e-stop button pressed 
 
Reaction: automatic and manual operation of the Desenfornador motors is inhibited  
 
Remedy: Checking the status of the machine, the absence of personnel near it and reset the e-stop button. 
 
 
F3005-532SQE7 Porta Lado PP1 do DESENFORNADOR Aberta 
Cause: door open 
 
Reaction: Desenfornador motors automatic and manual running inhibited. 
 
Remedy: Check the status of the machine, ensure no personnel are inside or nearby, and close the door 
 


--- PAGE 82 ---
       
82/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
F3006-533SQE1 Porta Lado L13 do DESENFORNADOR Aberta 
Cause: door open 
 
Reaction: Desenfornador motors automatic and manual running inhibited. 
 
Remedy: Check the status of the machine, ensure no personnel are inside or nearby, and close the door 
 
 
F3011-521SBE7 Falha do Botão de Paragem de Emergência da Porta Lado PP1 do DESENFORNADOR 
Cause: e-stop button malfunction 
 
Reaction: Automatic and manual operation of the Desenfornador motors is inhibited. 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the emergency button. 
• Verify the integrity of the cable. 
 
 
F3012-522SBE1 Falha do Botão de Paragem de Emergência da Porta Lado L13 do DESENFORNADOR 
Cause: e-stop button malfunction 
 
Reaction: Automatic and manual operation of the Desenfornador motors is inhibited. 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the emergency button. 
• Verify the integrity of the cable. 
 
 
F3014-532SQE7 Falha da Porta Lado PP1 do DESENFORNADOR 
Cause: door malfunction 
 
Reaction: Automatic and manual operation of the Desenfornador motors is inhibited. 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the door interlock. 


--- PAGE 83 ---
       
83/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
• Verify the integrity of the cable. 
 
 
F3015-533SQE1 Falha da Porta Lado L13 do DESENFORNADOR 
Cause: door malfunction 
 
Reaction: Automatic and manual operation of the Desenfornador motors is inhibited. 
 
Remedy:  
• Check the wiring connections. 
• Inspect the integrity of the door interlock. 
• Verify the integrity of the cable. 
 
 
F3036-145QM1 Disjuntor do Circuito de Alimentação JB3 do DESENFORNADOR 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction: remote panel JB3 is not fully powered, automatic and manual operation of the Desenfornador motors is 
inhibited. 
 
Remedy:  
• Check the maximum power consumption of the connected loads. 
• Check the integrity of the connection wires 
• Check the integrity of the devices connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 
 
F3041-XCJB3 JB3 DESENFORNADOR Desconectado  
Cause: remote panel JB3 connector XCJB3 or XCJB3.1 unplugged. 
 
Reaction: automatic and manual operation of the Desenfornador motors is inhibited. 
 
Remedy: Plug in the connectors properly. 
 
 
F3044-1062SF2 Retrátil do DESENFORNADOR Não em Posição de Trabalho 
Cause: Reciprocator is not on the working limit switch 
 
Reaction: automatic and manual operation of the corresponding motors is inhibited. 


--- PAGE 84 ---
       
84/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
Remedy:  
• Check that the reciprocator is correctly positioned on the limit switch. 
• Check the correct position of the working limit switch. 
• Check the integrity of the limit switch. 
 
 
F3045-1061SF8 Cinta Intermediária do DESENFORNADOR Não em Posição de Trabalho 
Cause: Tela intermedia do Desenfornador is not on the working limit switch 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy:  
• Check that the belt is correctly positioned on the limit switch. 
• Check the correct position of the working limit switch. 
• Check the integrity of the limit switch. 
 
 
F3046-816M2 Limite de Torque do Retrátil do DESENFORNADOR Atingido 
Cause: motor torque safety limit reached. 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy:  
• Inspect for mechanical issues. 
 
 
F3047-820M2 Limite de Torque do Movimento CIMA/BAIXO do Retrátil do DESENFORNADOR Atingido 
Cause: motor torque safety limit reached. 
 
Reaction: automatic and manual operation for the corresponding motor is inhibited. 
 
Remedy:  
• Inspect for mechanical issues. 
 
 
F3054-817SF1 Interruptor de Limite Positivo da Retrátil do DESENFORNADOR 
Cause: safety overtravel limit switch reached. 
 


--- PAGE 85 ---
       
85/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
Reaction: automatic operation inhibited for the corresponding motor. 
 
Remedy:  
• Check the set position values for the movement. 
• Inspect for mechanical issues. 
• Check the wiring of the limit switch. 
• Check the integrity of the limit switch. 
Once resolved, activate the manual cycle for the Desenfornador machine and move the motor in the opposite direction 
using the manual commands. 
 
 
F3055-817SF3 Interruptor de Limite Negativo da Retrátil do DESENFORNADOR 
Cause: safety overtravel limit switch reached. 
 
Reaction: automatic operation inhibited for the corresponding motor. 
 
Remedy:  
• Check the set position values for the movement. 
• Inspect for mechanical issues. 
• Check the wiring of the limit switch. 
• Check the integrity of the limit switch. 
Once resolved, activate the manual cycle for the Desenfornador machine and move the motor in the opposite direction 
using the manual commands. 
 
 
F3056-821SF3 Interruptor de Limite Positivo do Movimento CIMA/BAIXO da Reetrátil do DESENFORNADOR 
Cause: safety overtravel limit switch reached. 
 
Reaction: automatic operation inhibited for the corresponding motor. 
 
Remedy:  
• Check the set position values for the movement. 
• Inspect for mechanical issues. 
• Check the wiring of the limit switch. 
• Check the integrity of the limit switch. 
Once resolved, activate the manual cycle for the Desenfornador machine and move the motor in the opposite direction 
using the manual commands. 
 
 


--- PAGE 86 ---
       
86/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
F3057-821SF1 Interruptor de Limite Negativo do Movimento CIMA/BAIXO da Retrátil do DESENFORNADOR 
Cause: safety overtravel limit switch reached. 
 
Reaction: automatic operation inhibited for the corresponding motor. 
 
Remedy:  
• Check the set position values for the movement. 
• Inspect for mechanical issues. 
• Check the wiring of the limit switch. 
• Check the integrity of the limit switch. 
Once resolved, activate the manual cycle for the Desenfornador machine and move the motor in the opposite direction 
using the manual commands. 
 
 
F3101-1062S Falha de Comunicação do Hub Digital do DESENFORNADOR 
Cause: missing IO-Link communication with the node. 
 
Reaction: Automatic and manual operation of the Desenfornador motors is inhibited. 
 
Remedy:  
• Check the cable wiring. 
• Check the cable integrity  
• Check if the IO-Link slave is connected to the correct port on the master block. 
 


--- PAGE 87 ---
       
87/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
6.5 MOTORS 
 
FMXX0X-XXXMX : ‘Motor Name’ : Disjuntor XXXQMX Desarmado 
Cause: protection tripped due to overcurrent or short circuit. 
 
Reaction: automatic and manual operation of the corresponding motor is inhibited. 
 
Remedy:  
• Check the maximum power consumption of the connected load. 
• Check the integrity of the connection wires 
• Check the integrity of the device connected to the protection 
• Check the correct set current value for the protection if it is adjustable. 
 
 
FMXX0X-XXXMX : ‘Motor Name’ : Falha Profinet XXXUX 
Cause: missing PROFINET communication with the drive. 
 
Reaction: automatic and manual operation of the corresponding motor is inhibited. 
 
Remedy:  
• Check the ethernet cable;  
• Check if the ethernet node is powered. 
 
 
FMXX0X-XXXMX: ‘Motor Name’ : Falha do Inversor XXXUX 
Cause: motor drive fault. 
 
Reaction: automatic and manual operation of the corresponding motor is inhibited. 
 
Remedy:  
• 
Check the error code displayed on the unit and refer to its manual for the cause and solution. 
 
 
FMXX0X-XXXMX: ‘Motor Name’ : XXXQSX Desconectado 
Cause: motor disconnector in the OFF position. 
 
Reaction: automatic and manual operation of the corresponding motor is inhibited. 


--- PAGE 88 ---
       
88/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
Remedy:  
• Switch the disconnector to the ON position. 
 
 


--- PAGE 89 ---
       
89/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
7 NOTE 
 
 
 
 
 
 
 
 
 
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________
_________________________________________________________________________________________


--- PAGE 90 ---
       
90/90 
HMI OPERATOR MANUAL - BKR-G-L 4000x32– Work nr.. 2023-108 
 
ALITECH SRL 
Viale Caproni 15/17 
38068 Rovereto (TN) 
+39 0464 455400 
 info@alitechbaking.com 
 
PUBLISHER + COPYRIGHT
 
 
This document and all accompanying illustrations are 
protected by copyright. 
Any unauthorized use, even partial, without prior 
written consent from the publisher is illegal and may 
result in prosecution. 
This applies in particular to reproductions, 
translations, microfilming, storage and processing in 
digital systems. 
 
 
 
 
 
 
 
 
