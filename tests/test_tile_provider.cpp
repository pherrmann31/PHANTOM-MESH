#include "graphics/map/TileProvider.h"
#include "graphics/map/MapTileSettings.h"
#include <cassert>
#include <iostream>
int main() {
    assert(TileProvider::url("/maps/osm/13/4210/2819.png").empty());
    const int idx = TileProvider::addTemplate("Example", "https://example.invalid/{z}/{x}/{y}.png");
    TileProvider::selectTemplate(idx);
    assert(TileProvider::url("/maps/osm/13/4210/2819.png") == "https://example.invalid/13/4210/2819.png");
    assert(TileProvider::url("/maps/osm/13/4210/2819.jpg") == "https://example.invalid/13/4210/2819.png");
    assert(TileProvider::url("/maps/osm2026/13/4210/2819.png") == "https://example.invalid/13/4210/2819.png");
    assert(TileProvider::url("/map/3/8/1.png").empty());
    assert(TileProvider::url("/map/4/-1/5.png").empty());
    assert(TileProvider::url("/map/99/1/1.png").empty());
    assert(TileProvider::url("/map/3/1/1.png.bak").empty());
    MapTileSettings::setOfflineOnly(true);
    assert(TileProvider::url("/maps/osm/13/4210/2819.png").empty());
    assert(TileProvider::url(13,4210,2819).empty());
    MapTileSettings::setOfflineOnly(false);
    assert(TileProvider::url(13,4210,2819)=="https://example.invalid/13/4210/2819.png");
    const int osm=TileProvider::addTemplate(TileProvider::DefaultOsmStyle,TileProvider::DefaultOsmUrl);
    TileProvider::selectTemplate(osm);
    assert(TileProvider::url("/maps/PHANTOM-OSM/13/4210/2819.png")=="https://tile.openstreetmap.org/13/4210/2819.png");
    assert(TileProvider::isPublicOsmUrl(TileProvider::url()));
    assert(!TileProvider::isPublicOsmUrl("https://tile.openstreetmap.org.example.invalid/13/1/1.png"));
    MapTileSettings::setOfflineOnly(true);
    assert(TileProvider::url(13,4210,2819).empty());
    MapTileSettings::setOfflineOnly(false);
    MapTileSettings::setTileProvider(-1);
    assert(TileProvider::url().empty());
    MapTileSettings::setTileProvider(1234);
    assert(TileProvider::url().empty());
    std::cout << "Tile provider regression tests passed\n";
}
