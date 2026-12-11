// Position the native middle box so all three center subregions share the
// screen's midpoint. If side islands constrain the space, keep a clear gap.
function boxPosition(length, leading, middle, trailing, startLimit, endLimit) {
    var total = leading + middle + trailing;
    var start = (length - total) / 2;
    if (endLimit - startLimit >= total)
        start = Math.max(startLimit, Math.min(endLimit - total, start));
    else
        start = Math.max(0, Math.min(Math.max(0, length - total), start));
    return Math.round(start + leading);
}
