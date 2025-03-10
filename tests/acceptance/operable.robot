*** Settings ***
Documentation     Initial testing to get the tests up and running, will remove this later but this will act as the first hold.

Library          Browser

*** Test Cases ***
Test Basic functionality
    New Browser    chromium    headless=False
    New Page    https://broken-workshop.dequelabs.com/
    Take Screenshot
    &{Screenshot_variable}=    Take Screenshot    filename=temp.png
    Log    &{Screenshot_variable}