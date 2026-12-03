// Compile against current src/display.cpp; use test states instead of hardware.
unsigned long manualClock=0;
#include "src/display.cpp"
#include <filesystem>
int main(int argc,char**argv){
 if(argc!=2)return 1;std::filesystem::create_directories(argv[1]);
 auto render=[&](const char*name,const DisplayState&s){beginDisplay();manualClock+=250;serviceDisplay(s);for(int n=0;n<200&&painting;++n)serviceDisplay(s);tft.save(std::string(argv[1])+"/"+name+".ppm");};
 DisplayState s;s.tackName="Port";s.mode=DisplayMode::Lifted;s.headingValid=true;s.referenceSaved=true;s.heading=154;s.reference=146;s.change=8;s.gps.speedValid=true;s.gps.knots=5.2;s.gps.status=GpsStatus::Fix;s.windEstimateValid=true;s.windFrom=106;
 render("screen-large-lifted",s);
 s.tackName="Starboard";s.heading=30;s.reference=30;s.change=0;s.mode=DisplayMode::OnReference;s.windFrom=70;s.windReferenceStarboard=true;render("screen-steady",s);
 s.heading=38;s.change=-8;s.mode=DisplayMode::Pending;render("screen-pending",s);
 s.mode=DisplayMode::Headed;s.showNgz=true;render("screen-ngz-headed",s);
 s.showNgz=false;s.headingValid=false;s.mode=DisplayMode::CompassLost;render("screen-compass-lost",s);
 s=DisplayState{};s.headingValid=true;s.heading=146;s.mode=DisplayMode::SelectTack;render("screen-select-tack",s);
 s.tackName="Port";s.mode=DisplayMode::SetReference;render("screen-save-reference",s);
 s.showNgz=true;render("screen-ngz-no-estimate",s);
}
