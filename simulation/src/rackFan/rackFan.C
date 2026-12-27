// fvOption "rackFan": a fan as a momentum source in a cellSet with a P-Q curve
//   dp(Q) = dpMax*(1 - (Q/qMax)^2),  force per unit volume = dp/(rho*thick)
#include "cellSetOption.H"
#include "addToRunTimeSelectionTable.H"
#include "fvMatrices.H"

namespace Foam
{
namespace fv
{

class rackFan
:
    public cellSetOption
{
    vector dir_;
    scalar dpMax_, qMax_, thick_, rho_, dp_;

public:

    TypeName("rackFan");

    rackFan
    (
        const word& name,
        const word& modelType,
        const dictionary& dict,
        const fvMesh& mesh
    )
    :
        cellSetOption(name, modelType, dict, mesh),
        dir_(coeffs_.get<vector>("dir")),
        dpMax_(coeffs_.get<scalar>("dpMax")),
        qMax_(coeffs_.get<scalar>("qMax")),
        thick_(coeffs_.get<scalar>("thick")),
        rho_(coeffs_.getOrDefault<scalar>("rho", 1.18)),
        dp_(0.5*dpMax_)
    {
        dir_.normalise();
        fieldNames_.resize(1, "U");
        fv::option::resetApplied();
    }

    virtual void addSup(fvMatrix<vector>& eqn, const label fieldi)
    {
        const volVectorField& U = eqn.psi();
        const scalarField& V = mesh_.V();

        scalar sumUV = 0, sumV = 0;
        for (const label celli : cells_)
        {
            sumUV += (U[celli] & dir_)*V[celli];
            sumV += V[celli];
        }
        reduce(sumUV, sumOp<scalar>());
        reduce(sumV, sumOp<scalar>());

        // volume/thickness = cross-section area
        const scalar Q = sumUV/thick_;
        const scalar r = min(max(Q/qMax_, scalar(0)), scalar(1.5));
        dp_ += 0.2*(dpMax_*(1 - r*r) - dp_);

        DimensionedField<vector, volMesh> Su
        (
            IOobject
            (
                name_ + "Su",
                mesh_.time().timeName(),
                mesh_.thisDb(),
                IOobject::NO_READ,
                IOobject::NO_WRITE,
                false
            ),
            mesh_,
            dimensionedVector(eqn.dimensions()/dimVolume, Zero)
        );
        for (const label celli : cells_)
        {
            Su[celli] = (dp_/(rho_*thick_))*dir_;
        }
        eqn += Su;

        if (mesh_.time().timeIndex() % 100 == 0)
        {
            Info<< "rackFan " << name_ << " Q= " << Q << " dp= " << dp_ << endl;
        }
    }

    virtual bool read(const dictionary& dict)
    {
        return cellSetOption::read(dict);
    }
};

defineTypeNameAndDebug(rackFan, 0);
addToRunTimeSelectionTable(option, rackFan, dictionary);

} // End namespace fv
} // End namespace Foam
