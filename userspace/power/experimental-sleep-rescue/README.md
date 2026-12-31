# Surveillance after early wake-up: experimental candidate

This working copy contains a security-monitoring candidate and its reference launcher from December. After an interruption of a measurement, the candidate tries to request sleep again and periodically checks the battery by means of a private alarm; it gives up if its safety conditions are not met. A shutdown request can be made at low battery under certain conditions.

**Do not run these scripts on a phone as a ready-to-use solution.** The launcher depends in particular on an external observer that is not included; the identity of the version used on the phone has not been established by this publication. Battery, cable and RTC paths and the effective wake-up capability must be qualified for each device. A software threshold does not protect against a complete lock-up. The code is provided for review and simulation, not as a guarantee of overnight protection.

```sh
python3 -m unittest discover -s . -p 'test_*.py'
```

The 46 tests pass with out-of-device doubles. The test triggers neither real sleep nor real shutdown; it does not validate physical RTC resumption, cable detection or the safety of the complete system. The current suite must be compared with the installed version before any integration into a recipe.