// geant4-bench-lab: ray-box DistanceToIn on a fixed ray set. SPDX-License-Identifier: Apache-2.0
//
//   raybox_micro dump RAYS.csv        print id,class,distance (hexadecimal floats, "inf" for a miss)
//   raybox_micro time RAYS.csv N      run the whole ray set N times and print a checksum
//
// Links against Geant4. In the VecGeom build, G4Box is Geant4's wrapper around VecGeom's box.
#include "G4Box.hh"
#include "G4ThreeVector.hh"
#include "geomdefs.hh"

#include <cinttypes>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <memory>
#include <string>
#include <vector>

struct Ray
{
  G4ThreeVector p, v;
};

int main(int argc, char** argv)
{
  const std::string mode = argc > 1 ? argv[1] : "";
  if (!((mode == "dump" && argc == 3) || (mode == "time" && argc == 4))) {
    std::fprintf(stderr, "usage: %s dump RAYS.csv | time RAYS.csv N\n", argv[0]);
    return 2;
  }

  std::ifstream in(argv[2]);
  std::string line;
  std::vector<Ray> rays;
  std::vector<std::string> labels;
  std::getline(in, line);  // header
  while (std::getline(in, line)) {
    const auto comma = line.find(',', line.find(',') + 1);
    labels.push_back(line.substr(0, comma));
    double x[6];
    const char* s = line.c_str() + comma;
    for (double& value : x) {
      char* end = nullptr;
      if (*s != ',') {
        std::fprintf(stderr, "bad line: %s\n", line.c_str());
        return 1;
      }
      value = std::strtod(s + 1, &end);
      s = end;
    }
    rays.push_back({{x[0], x[1], x[2]}, {x[3], x[4], x[5]}});
  }
  if (rays.empty()) {
    std::fprintf(stderr, "no rays in %s\n", argv[2]);
    return 1;
  }

  // Called through the base class, as Geant4's navigator does.
  const std::unique_ptr<G4VSolid> box(new G4Box("box", 50., 50., 75.));

  if (mode == "dump") {
    std::puts("id,class,distance");
    for (std::size_t i = 0; i < rays.size(); ++i) {
      const double d = box->DistanceToIn(rays[i].p, rays[i].v);
      if (d >= kInfinity) std::printf("%s,inf\n", labels[i].c_str());
      else std::printf("%s,%a\n", labels[i].c_str(), d);
    }
    return 0;
  }

  const long repeats = std::strtol(argv[3], nullptr, 10);
  std::uint64_t checksum = 0;
  for (long r = 0; r < repeats; ++r) {
    for (const Ray& ray : rays) {
      const double d = box->DistanceToIn(ray.p, ray.v);
      std::uint64_t bits;
      std::memcpy(&bits, &d, sizeof bits);
      checksum += bits;  // keeps the result live at the cost of one add
    }
  }
  std::printf("rays=%zu repeats=%ld checksum=%016" PRIx64 "\n", rays.size(), repeats, checksum);
}
