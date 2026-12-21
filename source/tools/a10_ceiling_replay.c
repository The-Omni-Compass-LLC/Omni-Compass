/* SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
 * Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
 * Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
 * Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
 * All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
 *
 * Trace-driven replay of the omni-v23 capped A10 max-dial clock ceiling (versions/v23/omni_controller/gpu_compass.py, the
 * steady hold under the power cap), a second implementation written apart from the Python, for an outside reading of
 * 20 December 2026. It reads results/gpu/a10-v23-replay/trace.csv on standard input, predicts each ceiling from the
 * telemetry, then compares the ceiling and the rule the governor logged; it exits 0 only when all 2,433 agree.
 * There is no device access. All inputs and outputs are numbers. tests/test_a10_ceiling_replay.py builds and runs it.
 */
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <math.h>

typedef struct {
    uint16_t history[200];
    unsigned n, cursor, ceiling;
} Cap;
typedef struct { unsigned ceiling, learned; int hold; } Result;

/* Upper median, as in the frozen V23 busy-clock rule. */
static unsigned median(const Cap *s) {
    uint16_t v[200];
    for (unsigned i=0;i<s->n;i++) {
        unsigned j=i;
        while(j && v[j-1]>s->history[i]) { v[j]=v[j-1]; j--; }
        v[j]=s->history[i];
    }
    return s->n ? v[s->n/2] : 0;
}

/* Only for the measured setup. Power is in mW, clocks in whole MHz.
   The capture used a 105 W cap below the 150 W board default. */
static Result update(Cap *s, unsigned util, unsigned draw, unsigned limit,
                     unsigned mhz, int valid) {
    if (s->ceiling==1695 && limit>=104000 && util>=90) {
        s->history[s->cursor]=(uint16_t)mhz;
        s->cursor=(s->cursor+1)%200;
        if (s->n<200) s->n++;
    }
    unsigned m=s->n>=15 ? median(s) : 0;
    int hold=valid && util>=95 && (uint64_t)draw*100 >= (uint64_t)limit*97 && m;
    unsigned f=hold ? ((m+7)/15)*15 : 1695;
    if (f<210) f=210;
    if (f>1695) f=1695;
    s->ceiling=f;
    return (Result){f,m,hold};
}

/* Normalized CompassLaw force with the guard. Input v is the filtered rate.
   Used only in a separate numerical check. It does not select the steady
   capped ceiling. Assumes positive authority and finite normalized inputs. */
static double force(double p,double v,double center,double wall,
                    double kp,double kd,double authority) {
    if (p>=wall) return authority;
    double f=authority*tanh((kp*(p-center)+kd*v)/authority);
    return (f<0 && v>0 && p>center) ? 0 : f;
}
int main(void) {
    char buf[512],name[60];
    unsigned trial=0,step=0,n=0,nhold=0,writes=0,release=0,errors=0,tests=0;
    Cap state={0};
    if (!fgets(buf,sizeof buf,stdin)) return 2;
    while (fgets(buf,sizeof buf,stdin)) {
        unsigned id,j,u,w,l,mhz,valid,logged;
        if (sscanf(buf,"%u,%u,%u,%u,%u,%u,%u,%u,%59s",&id,&j,&u,&w,&l,&mhz,&valid,&logged,name)!=9) return 2;
        if (id!=trial) {
            if (id!=trial+1) return 2;
            state=(Cap){.ceiling=1695};
            trial=id;
            step=0;
        }
        if (j!=step++ || l!=105000 || u>100 || mhz>1695 || valid>1) return 2;
        unsigned prev=state.ceiling;
        Result r=update(&state,u,w,l,mhz,valid);
        n++;
        nhold+=r.hold;
        writes+=(prev!=r.ceiling && r.ceiling<1695);
        release+=(prev<1695 && r.ceiling==1695);
        if (r.ceiling!=logged || (strcmp(name,"steady_under_limit")==0)!=r.hold) {
            fprintf(stderr,"mismatch trial %u step %u predicted %u recorded %u\n",trial,j,r.ceiling,logged);
            errors++;
        }
    }
    for (int i=-100;i<=200;i++) for (int j=-100;j<=100;j++) {
        double f=force(i/100.,j/100.,.4,.95,1.,6.*(2.*sqrt(2.)-1.),1.);
        if (!isfinite(f) || fabs(f)>1.) errors++;
        tests++;
    }
    printf("Trials %u, decisions %u, steady holds %u, ceiling writes %u, early releases %u, force bound samples %u, errors %u\n",
           trial,n,nhold,writes,release,tests,errors);
    return errors || n!=2433 || trial!=15;
}
