/* Inner pages reuse ACG's locally mirrored source menu/header/reveal libraries. */
document.addEventListener('DOMContentLoaded', function () {
  window.BreakdanceFrontend = window.BreakdanceFrontend || {};
  window.BreakdanceFrontend.data = {
    homeUrl: '/', BASE_BREAKPOINT_ID: 'breakpoint_base',
    breakpoints: [
      { id: 'breakpoint_base', label: 'Desktop', defaultPreviewWidth: '100%' },
      { id: 'breakpoint_tablet_landscape', maxWidth: 1119 },
      { id: 'breakpoint_tablet_portrait', maxWidth: 1023 },
      { id: 'breakpoint_phone_landscape', maxWidth: 767 },
      { id: 'breakpoint_phone_portrait', maxWidth: 479 }
    ]
  };
  new BreakdanceHeaderBuilder('.breakdance .bde-header-builder-293-100', '100', false);
  new AwesomeMenu('.breakdance .bde-menu-293-126 .breakdance-menu', {
    dropdown: { openOnClick: false, mode: { desktop: 'dropdown' }, placement: 'left', animation: 'fade' },
    mobile: { breakpoint: 'breakpoint_phone_landscape', mode: 'accordion', followLinks: true },
    link: { effect: '' }
  });
  var footerEntrances = [
    ['.breakdance .bde-column-365-145', 0],
    ['.breakdance .bde-column-365-146', 100],
    ['.breakdance .bde-column-365-147', 200],
    ['.breakdance .bde-div-365-132', 300]
  ];
  footerEntrances.forEach(function ([selector, delay]) {
    new BreakdanceEntrance(selector, {
      animation_type: 'slideUp',
      duration: { number: 800, unit: 'ms', style: '800ms' },
      delay: { number: delay, unit: 'ms', style: delay + 'ms' },
      advanced: { distance: { number: 20, unit: 'px', style: '20px' } }
    });
  });
  if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.querySelectorAll('.acg-reveal').forEach(function (element, index) {
      element.setAttribute('data-acg-reveal-id', String(index));
      new BreakdanceEntrance('[data-acg-reveal-id="' + index + '"]', {
        animation_type: 'slideUp',
        duration: { number: 800, unit: 'ms', style: '800ms' },
        advanced: { once: true, distance: { number: 30, unit: 'px', style: '30px' } }
      });
    });
  }
});
