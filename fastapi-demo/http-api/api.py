# GET        Used for object retrieval
# POST       Used for object creation and object actions
# PUT        Used for object update
# DELETE     Used for object deletion

import requests
# requests.get(url, params={key: value}, args)
#  requests.post(url, params={key: value}, args)
#  requests.put(url, params={key: value}, args)
#  requests.patch(url, params={key: value}, args)
#  requests.delete(url, params={key: value}, args)




# Making a GET request
r = requests.get('https://api.github.com/ / users / shekinahwebdev')

# check status code for response received
# success code - 200
print(r)

# print content of request
print(r.content)

# Making a POST request
r = requests.post('https://httpbin.org//// / post', data ={'key':'value'})
print(r.json())