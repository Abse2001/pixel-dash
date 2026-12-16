/* Local conservative broad-phase cache fix for CSXCAD 0.6.2.
 * Derived from LGPL-3-or-later CSXCAD interface/algorithm by Thorsten Liebig.
 * No winding test, geometry, operator mathematics or tolerance is changed.
 * Original CSPrimLinPoly::Update is called first and its return is preserved.
 */
#include "CSPrimLinPoly.h"
#include "CSTransform.h"
#include <dlfcn.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <atomic>
#include <limits>
static std::atomic<unsigned long long> enabled(0), fallback(0);
__attribute__((destructor)) static void receipt() {
 std::fprintf(stderr,"AABB_CULL_UPDATE_RECEIPT supported=%llu fallback=%llu\n",enabled.load(),fallback.load());
}
bool CSPrimLinPoly::Update(std::string* ErrStr) {
 using Original=bool (*)(CSPrimLinPoly*, std::string*);
 static Original original=reinterpret_cast<Original>(dlsym(RTLD_NEXT,"_ZN13CSPrimLinPoly6UpdateEPNSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEE"));
 if (!original) {std::fprintf(stderr,"AABB_CULL: original Update symbol unavailable; refusing runtime\n");std::abort();}
 bool ok=original(this,ErrStr);
 bool safe=ok && m_MeshType==CARTESIAN && (m_PrimCoordSystem==CARTESIAN || m_PrimCoordSystem==UNDEFINED_CS) && m_BoundBox_CoordSys==CARTESIAN && (!m_Transform || !m_Transform->HasTransform());
 const int n=GetNormDir();const size_t qty=GetQtyCoords();const double h=GetLength(),e=GetElevation();
 safe=safe && qty>=3 && n>=0 && n<3 && std::isfinite(e) && std::isfinite(h) && h!=0;
 double bounds[6]={0,0,0,0,0,0};
 if(safe) {
  int p=(n+1)%3,pp=(n+2)%3;
  bounds[2*p]=bounds[2*pp]=std::numeric_limits<double>::infinity();bounds[2*p+1]=bounds[2*pp+1]=-std::numeric_limits<double>::infinity();
  for(size_t i=0;i<qty;i++) {
   double x=GetCoord(2*i),y=GetCoord(2*i+1);
   if(!std::isfinite(x)||!std::isfinite(y)){safe=false;break;}
   if(x<bounds[2*p])bounds[2*p]=x;if(x>bounds[2*p+1])bounds[2*p+1]=x;
   if(y<bounds[2*pp])bounds[2*pp]=y;if(y>bounds[2*pp+1])bounds[2*pp+1]=y;
  }
  bounds[2*n]=h>0?e:e+h;bounds[2*n+1]=h>0?e+h:e;
  for(int i=0;i<6;i++) if(!std::isfinite(bounds[i]) || bounds[i]!=m_BoundBox[i])safe=false;
 }
 // This flag is read only by IsInsideBox (candidate >=0) and debug printing.
 // Negative results exclude only a primitive whose exact AABB is disjoint.
 if(safe){m_BoundBoxValid=true;enabled++;}else fallback++;
 return ok;
}
