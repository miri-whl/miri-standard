# Project Maturity Model

This document describes the maturity model for the miri-standard project, defining the different phases of project
development and the criteria for advancement between phases.

## Maturity Phases

### Phase 1: Incubation

**Current Phase: Incubation.**

The project is in its initial development phase, establishing foundational elements and building community.

#### Criteria for Incubation Phase

- [x] Basic project structure established
- [x] Initial governance documents created
- [x] Code of Conduct adopted
- [x] Contributing guidelines established
- [x] Open source license applied (MIT)
- [x] Initial standards documentation
- [ ] Community engagement initiated
- [x] Basic CI/CD pipeline established

#### Goals for Incubation Phase

- Establish core project infrastructure
- Define initial standards and specifications
- Build initial community of contributors
- Create foundational documentation
- Establish development processes

### Phase 2: Development

The project has established its foundation and is actively developing standards and building community.

#### Criteria for Development Phase

- [ ] At least 3 active maintainers from different organizations
- [x] Published initial version of core standards
- [ ] Active community participation (issues, discussions, contributions)
- [ ] Regular community meetings established
- [ ] Documentation covers all major use cases
- [x] Reference implementation or examples available
- [x] Established testing and validation processes

Three of these are met as of 0.12.0, and what each rests on is worth stating rather than asserting. Eleven
specifications are published, with their check definitions and JSON Schemas attached to every release as an
installable package. `miri-py` is the reference linter, and the fixture pack ships five suites of recipes and
goldens to run it against. `make check` gates twenty-three validators, each of which CI runs as its own step,
and four of the five fixture suites are mutation-tested — every attack is required to be caught by its own
assertion.

Documentation coverage is not ticked because the Go and Rust suites are scope sketches rather than
specifications. The other three are community criteria; see Current Status below.

#### Goals for Development Phase

- Mature the core standards and specifications
- Grow the contributor community
- Establish interoperability testing
- Create comprehensive documentation
- Build ecosystem adoption

### Phase 3: Stable

The project has mature standards with proven adoption and a thriving community.

#### Criteria for Stable Phase

- [ ] Standards have been implemented by multiple independent organizations
- [ ] Demonstrated interoperability between implementations
- [ ] Active community with regular contributions
- [ ] Comprehensive test suite and validation tools
- [ ] Regular release cycle established
- [ ] Security review completed
- [ ] Performance benchmarks established
- [ ] Backward compatibility guarantees

#### Goals for Stable Phase

- Maintain stability and backward compatibility
- Continue evolution through community-driven process
- Support ecosystem growth
- Provide long-term maintenance and support

### Phase 4: Graduated

The project has achieved widespread adoption and is considered a mature, stable standard in its domain.

#### Criteria for Graduated Phase

- [ ] Widespread industry adoption
- [ ] Multiple conformant implementations
- [ ] Proven production usage at scale
- [ ] Active governance and maintenance
- [ ] Clear succession planning for maintainers
- [ ] Integration with other major standards or frameworks
- [ ] Regular security audits and updates

#### Goals for Graduated Phase

- Maintain the standard as a stable, reliable foundation
- Continue innovation through extensions and new versions
- Mentor related projects and standards
- Provide industry leadership

## Advancement Process

### Review Criteria

Advancement between phases requires:

1. **Self-Assessment**: Project maintainers evaluate against phase criteria
2. **Community Review**: Open review period for community feedback
3. **Maintainer Approval**: Final approval by the project maintainer (by the Steering Committee once one is formed)
4. **Documentation Update**: Update all relevant documentation to reflect new phase

### Review Schedule

- **Quarterly Reviews**: Progress against current phase criteria
- **Annual Assessment**: Formal evaluation for phase advancement
- **Ad-hoc Reviews**: Can be requested by maintainers or community

## Current Status

**Phase**: Incubation  
**Last Review**: 2026-12-23 (0.12.0)  
**Next Review**: With the 1.0 milestone

The phase has not advanced although three Development criteria are met, because the ones that remain are about
people rather than documents: three maintainers from different organizations, active community participation,
and regular meetings. A single-maintainer project does not tick those by shipping, and recording them as met
would be the kind of claim this project asks its own artifacts not to make.

### Progress Tracking

#### Incubation Phase Progress

- [x] Project structure: Complete
- [x] Governance documents: Complete
- [x] Code of Conduct: Complete
- [x] Contributing guidelines: Complete
- [x] License: Complete (MIT)
- [x] Initial standards: Complete
- [ ] Community engagement: Planned
- [x] CI/CD pipeline: Basic CI in place (markdown lint, spell check, link check, structure validation)

### Metrics

The project tracks the following metrics to assess maturity:

#### Community Metrics

- Number of contributors
- Number of organizations represented
- Community meeting attendance
- Issue and PR activity
- Discussion participation

#### Technical Metrics

- Standards coverage and completeness
- Implementation adoption
- Interoperability test results
- Security assessment status
- Performance benchmarks

#### Adoption Metrics

- Number of implementations
- Production deployments
- Industry feedback and case studies
- Integration with other projects

## Resources

### Documentation

- Project Roadmap *(to be created)*
- [Technical Specifications](standards/) *(to be populated)*
- Implementation Guide *(to be created)*

### Community

- [Community Guidelines](community/) *(to be created)*
- Meeting Notes *(to be created)*
- Special Interest Groups *(to be created)*

---

This maturity model is based on best practices from successful open source standards projects and will be updated as the
project evolves.
