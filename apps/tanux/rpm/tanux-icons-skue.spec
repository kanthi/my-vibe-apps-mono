Name:           tanux-icons-skue
Version:        45.0
Release:        1%{?dist}
Summary:        Tanux Minimal Skue icon theme
License:        MIT
BuildArch:      noarch

Source0:        tanux-minimal-skue.tar.gz

Requires:       breeze-icon-theme
Requires:       hicolor-icon-theme

%description
Skeuomorphic icon theme (apps, places, and monochrome system tray status
icons) for Tanux KDEKute, falling back to Breeze for unstyled icons.

%install
install -d %{buildroot}%{_datadir}/icons
tar -xzf %{SOURCE0} -C %{buildroot}%{_datadir}/icons

%files
%{_datadir}/icons/tanux-minimal-skue/
