def flatten(li):
    if li is None:
        return []
    
    result = []
    for item in li:
        if isinstance(item, list):
            result.extend(flatten(item))
        else:
            result.append(item)
    return result