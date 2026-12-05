const NativeDate = Date;
const fixedNow = NativeDate.parse('2026-12-06T12:00:00.000Z');
function FixedDate(...args) {
  if (new.target) return Reflect.construct(NativeDate, args.length ? args : [fixedNow], new.target);
  return new NativeDate(fixedNow).toString();
}
Object.setPrototypeOf(FixedDate, NativeDate);
FixedDate.prototype = NativeDate.prototype;
FixedDate.now = () => fixedNow;
global.Date = FixedDate;
